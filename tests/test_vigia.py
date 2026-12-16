"""Rode com: python3 -m unittest -v   (só a biblioteca padrão; nenhum modelo, nenhuma câmera)"""
import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

from vigia import simulacao as sim
from vigia.detector import DetectorUltralytics, converter
from vigia.loja import carregar, montar
from vigia.painel import AoVivo, servidor
from vigia.registro import Registro
from vigia.regras import ALERTA, CAIXA, DEVOLVEU, EQUIPE, ESCONDEU, PEGOU, Evento, Motor, dentro
from vigia.tipos import Pessoa, Quadro

RAIZ = Path(__file__).resolve().parent.parent
LOJA = carregar(RAIZ / "loja.json")


def roda(quadros, loja=LOJA):
    m, ev = Motor(loja), []
    for q in quadros:
        ev += m.processar(q)
    return ev


def tipos(ev):
    return [e.tipo for e in ev]


def roteiro(inicio, passos):
    """Quadros limpos de um boneco só, para testes fora dos casos prontos."""
    return [Quadro(i / sim.FPS, (Pessoa(1, (0, 0, 1, 1), {k: (*v, 0.9) for k, v in c.items()}),))
            for i, c in enumerate(sim._ator(inicio, passos))]


class Casos(unittest.TestCase):
    """Cada caso roda com 50 tremores diferentes: o resultado não pode depender da sorte."""

    def confere(self, caso, alerta, precisa=()):
        for semente in range(50):
            t = tipos(roda(sim.DetectorSimulado(caso, semente).quadros()))
            self.assertEqual(t.count(ALERTA), int(alerta), (caso, semente, t))
            for p in precisa:
                self.assertIn(p, t, (caso, semente))

    def test_normal(self):
        self.confere("normal", False)

    def test_pegou_e_pagou(self):
        self.confere("pegou_pagou", False, [PEGOU, CAIXA])

    def test_pegou_e_devolveu(self):
        self.confere("pegou_devolveu", False, [PEGOU, DEVOLVEU])

    def test_pegou_escondeu_saiu_e_o_unico_alerta(self):
        self.confere("pegou_escondeu_saiu", True, [PEGOU, ESCONDEU])

    def test_equipe_repondo(self):
        self.confere("equipe_repondo", False, [EQUIPE])

    def test_guardou_e_pagou(self):
        self.confere("escondeu_pagou", False, [ESCONDEU, CAIXA])

    def test_guardou_e_devolveu(self):
        self.confere("escondeu_devolveu", False, [ESCONDEU, DEVOLVEU])

    def test_alerta_falso_conhecido_continua_documentado(self):
        self.confere("celular_no_bolso", True)
        self.assertIn("celular_no_bolso", sim.ERRO_CONHECIDO)


class NaoEhSorte(unittest.TestCase):
    def test_mesmos_gestos_da_equipe_sem_a_zona_da_equipe_viram_alerta(self):
        loja = replace(LOJA, zonas=tuple(z for z in LOJA.zonas if z.tipo != "equipe"))
        self.assertIn(ALERTA, tipos(roda(sim.DetectorSimulado("equipe_repondo").quadros(), loja)))

    def test_simulacao_entrega_so_o_contrato(self):
        q = next(iter(sim.DetectorSimulado("pegou_escondeu_saiu").quadros()))
        self.assertEqual(set(vars(q)), {"t", "pessoas"})
        self.assertEqual(set(vars(q.pessoas[0])), {"id", "caixa", "pontos"})

    def test_esconder_varios_e_devolver_um_ainda_alerta(self):
        r = roteiro(sim.SAIDA, sim.ENTRA + (sim.PEGA + sim.ESCONDE) * 2 + [("corpo", 1), ("prateleira", 1),
                    ("mao", "solta"), ("espera", 1)] + sim.VAI_EMBORA)
        t = tipos(roda(r))
        self.assertEqual((t.count(ESCONDEU), t.count(DEVOLVEU), t.count(ALERTA)), (2, 1, 1), t)

    def test_mao_no_bolso_sem_prateleira_nao_conta(self):
        self.assertEqual(roda(roteiro(sim.SAIDA, sim.ENTRA + sim.ESCONDE + sim.VAI_EMBORA)), [])

    def test_passar_rapido_pelo_caixa_nao_e_pagar(self):
        r = roteiro(sim.SAIDA, sim.ENTRA + sim.PEGA + sim.ESCONDE + [("anda", sim.CAIXA)] + sim.DO_CAIXA)
        self.assertIn(ALERTA, tipos(roda(r)))

    def test_um_alerta_so_mesmo_voltando_a_entrar(self):
        r = roteiro(sim.SAIDA, sim.ENTRA + sim.PEGA + sim.ESCONDE + sim.VAI_EMBORA + sim.ENTRA + sim.VAI_EMBORA)
        self.assertEqual(tipos(roda(r)).count(ALERTA), 1)

    def test_duas_pessoas_nao_se_misturam(self):
        a = list(sim.DetectorSimulado("pegou_escondeu_saiu").quadros())
        b = list(sim.DetectorSimulado("pegou_pagou").quadros())
        junto = [Quadro(i / sim.FPS, tuple(p for p in (a[i].pessoas if i < len(a) else ())) +
                        tuple(replace(p, id=2) for p in (b[i].pessoas if i < len(b) else ())))
                 for i in range(max(len(a), len(b)))]
        self.assertEqual([e.pessoa for e in roda(junto) if e.tipo == ALERTA], [1])


class Nota(unittest.TestCase):
    def _espera(self, seg):
        return roteiro(sim.SAIDA, sim.ENTRA + sim.PEGA + sim.ESCONDE + [("espera", seg)] + sim.VAI_EMBORA)

    def test_sinal_recente_alerta_e_sinal_velho_nao(self):
        self.assertIn(ALERTA, tipos(roda(self._espera(120))))
        self.assertNotIn(ALERTA, tipos(roda(self._espera(400))))

    def test_nota_cai_pela_metade_na_meia_vida(self):
        m = Motor(LOJA)
        q = roteiro(sim.SAIDA, sim.ENTRA + sim.PEGA)
        for x in q:
            m.processar(x)
        s = m.pessoas[1]
        s.nota = 64.0
        m.processar(Quadro(s.t + LOJA.regras.meia_vida, q[0].pessoas))
        self.assertAlmostEqual(s.nota, 32.0)

    def test_camera_travada_nao_vira_gesto(self):
        q = roteiro(sim.SAIDA, sim.ENTRA + [("prateleira", 0.2)])
        m = Motor(LOJA)
        ev = []
        for x in q:
            ev += m.processar(x)
        ev += m.processar(Quadro(q[-1].t + 60, q[-1].pessoas))
        self.assertEqual(ev, [])

    def test_sem_pontos_do_corpo_nao_quebra(self):
        self.assertEqual(roda([Quadro(i / 10, (Pessoa(1, (70, 400, 90, 500)),)) for i in range(20)]), [])


class Zonas(unittest.TestCase):
    def test_dentro(self):
        l_ = ((0, 0), (10, 0), (10, 4), (4, 4), (4, 10), (0, 10))
        self.assertTrue(dentro((2, 8), l_))
        self.assertFalse(dentro((8, 8), l_))

    def test_simulacao_recusa_outra_planta_em_vez_de_errar_calada(self):
        base = json.loads((RAIZ / "loja.json").read_text(encoding="utf-8"))
        for z in base["zonas"]:
            z["pontos"] = [[960 - x, y] for x, y in z["pontos"]]
        self.assertTrue(sim.planta_serve(LOJA))
        self.assertFalse(sim.planta_serve(montar(base)))
        tudo_equipe = tuple(replace(z, pontos=((0, 0), (960, 0), (960, 600), (0, 600))) if z.tipo == "equipe" else z
                            for z in LOJA.zonas)
        self.assertFalse(sim.planta_serve(replace(LOJA, zonas=tudo_equipe)))

    def test_loja_errada_explica(self):
        base = json.loads((RAIZ / "loja.json").read_text(encoding="utf-8"))
        for muda, texto in (({"zonas": base["zonas"][:2]}, "faltam zonas"), ({"guardar_dias": 0}, "guardar_dias"),
                            ({"regras": {"nao_existe": 1}}, "desconhecido"), ({"tela": [0, 1]}, "tela")):
            with self.assertRaisesRegex(ValueError, texto):
                montar({**base, **muda})


class Guarda(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.agora = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
        self.reg = Registro(Path(self.dir.name) / "a.jsonl", 7, lambda: self.agora)
        self.ev = Evento(12.0, 1, ALERTA, "Saída", 99, ({"passo": PEGOU, "t": 5.0, "zona": "x"},))

    def test_apaga_depois_do_prazo_e_so_depois(self):
        self.reg.abrir(self.ev, True, "teste")
        self.agora += timedelta(days=6, hours=23)
        self.assertEqual(len(self.reg.listar()), 1)
        self.agora += timedelta(hours=1)
        self.assertEqual(self.reg.listar(), [])
        self.assertEqual(self.reg.arq.read_text(), "")

    def test_registro_nao_tem_imagem_nem_nome(self):
        a = self.reg.abrir(self.ev, True, "teste")
        self.assertEqual(set(a), {"id", "quando", "simulacao", "origem", "pessoa", "t", "nota", "cadeia", "estado",
                                  "conferido_em"})
        self.assertTrue(a["simulacao"])

    def test_pessoa_confere(self):
        a = self.reg.abrir(self.ev, True, "teste")
        self.assertEqual(a["estado"], "aguardando_conferencia")
        self.reg.responder(a["id"], "nada_de_errado")
        self.assertEqual(self.reg.listar()[0]["estado"], "nada_de_errado")
        with self.assertRaises(ValueError):
            self.reg.responder(a["id"], "culpado")


class Adaptador(unittest.TestCase):
    def test_nada_pesado_e_carregado(self):
        cod = ("import sys, vigia.detector, vigia.painel, vigia.__main__;"
               "print([m for m in ('ultralytics','torch','cv2') if m in sys.modules])")
        self.assertEqual(subprocess.run([sys.executable, "-c", cod], cwd=RAIZ, capture_output=True, text=True,
                                        check=True).stdout.strip(), "[]")

    def test_sem_arquivo_de_modelo_para_antes_de_baixar(self):
        with self.assertRaisesRegex(FileNotFoundError, "não baixa modelo"):
            DetectorUltralytics("x.mp4", "modelo-que-nao-existe.pt", (960, 600))

    def test_converte_para_o_tamanho_do_loja_json(self):
        lista = lambda v: NS(tolist=lambda: v)
        k = [[i * 10, i * 20, 0.8] for i in range(17)]
        r = NS(orig_shape=(1200, 1920), boxes=NS(id=lista([3.0]), xyxy=lista([[0, 0, 192, 120]])),
               keypoints=NS(data=lista([k])))
        (p,) = converter(r, (960, 600))
        self.assertEqual((p.id, p.caixa), (3, (0, 0, 96, 60)))
        self.assertEqual(p.pontos["punho_e"], (45, 90, 0.8))
        self.assertEqual(converter(NS(orig_shape=(1, 1), boxes=NS(id=None), keypoints=None), (960, 600)), ())


class Painel(unittest.TestCase):
    def abre(self, vivo=None):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        reg = Registro(Path(d.name) / "a.jsonl", 7)
        srv = servidor(LOJA, reg, 0, vivo(reg) if vivo else None)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.addCleanup(srv.parar_faxina)
        self.url = f"http://127.0.0.1:{srv.server_address[1]}"
        return reg

    def pede(self, caminho, dados=None, **cab):
        r = urllib.request.Request(self.url + caminho, None if dados is None else json.dumps(dados).encode(), cab)
        with urllib.request.urlopen(r, timeout=10) as x:
            corpo = x.read().decode()
        return corpo if caminho == "/" else json.loads(corpo)

    def test_do_alerta_a_conferencia(self):
        self.abre()
        self.assertIn("SIMULAÇÃO", self.pede("/"))
        self.assertTrue(self.pede("/api/caso/normal")["simulacao"])
        self.assertEqual(self.pede("/api/alertas", {"caso": "normal"}), [])
        (a,) = self.pede("/api/alertas", {"caso": "pegou_escondeu_saiu"})
        self.assertEqual([c["passo"] for c in a["cadeia"]], ["pegou", "escondeu", "saiu"])
        self.pede("/api/conferir", {"id": a["id"], "resposta": "merece_atencao"})
        self.assertEqual(self.pede("/api/alertas")[0]["estado"], "merece_atencao")

    def test_recusa_outro_site_e_pedido_torto(self):
        self.abre()
        for cab, codigo, dados in (({"Origin": "http://outro.site"}, 403, {"caso": "normal"}),
                                   ({"Host": "outro.site"}, 403, {"caso": "normal"}), ({}, 400, {"x": 1}), ({}, 400, [])):
            with self.assertRaises(urllib.error.HTTPError) as e:
                self.pede("/api/alertas", dados, **cab)
            self.assertEqual(e.exception.code, codigo)
            e.exception.close()

    def test_modo_ao_vivo_com_qualquer_detector(self):
        reg = self.abre(lambda r: AoVivo(LOJA, sim.DetectorSimulado("pegou_escondeu_saiu"), r, "teste"))
        for _ in range(100):
            v = self.pede("/api/vivo")
            if v["fim"]:
                break
            threading.Event().wait(0.05)
        self.assertIsNone(v["erro"])
        self.assertEqual(len(reg.listar()), 1)


if __name__ == "__main__":
    unittest.main()
