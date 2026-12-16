"""Painel local: só abre no próprio computador (127.0.0.1). Mostra a planta e os bonecos, nunca a imagem da câmera."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .regras import ALERTA, Motor
from .simulacao import CASOS, ERRO_CONHECIDO, DetectorSimulado

PAGINA = Path(__file__).with_name("painel.html")


def foto(quadro, motor):
    """O que a tela precisa de um quadro: pontos, nota e nível de cada pessoa."""
    pessoas = []
    for p in quadro.pessoas:
        nota, nivel = motor.situacao(p.id)
        s = motor.pessoas[p.id]
        pessoas.append({"id": p.id, "pontos": {k: [round(v[0], 1), round(v[1], 1)] for k, v in p.pontos.items()},
                        "nota": nota, "nivel": nivel, "equipe": s.equipe})
    return {"t": quadro.t, "pessoas": pessoas}


def ev_json(e):
    return {"t": e.t, "pessoa": e.pessoa, "tipo": e.tipo, "zona": e.zona, "nota": e.nota}


def rodar_caso(loja, caso):
    motor, quadros, eventos = Motor(loja), [], []
    for q in DetectorSimulado(caso).quadros():
        eventos += motor.processar(q)
        quadros.append(foto(q, motor))
    return quadros, eventos


class AoVivo:
    """Roda um detector numa linha à parte, abre os alertas no registro e guarda só o último quadro."""

    def __init__(self, loja, detector, registro, origem):
        self.loja, self.detector, self.registro, self.origem = loja, detector, registro, origem
        self.ultimo, self.eventos, self.erro, self.fim = None, [], None, False

    def rodar(self):
        motor = Motor(self.loja)
        try:
            for q in self.detector.quadros():
                for e in motor.processar(q):
                    self.eventos = (self.eventos + [ev_json(e)])[-50:]
                    if e.tipo == ALERTA:
                        self.registro.abrir(e, self.detector.simulacao, self.origem)
                self.ultimo = foto(q, motor)
        except Exception as e:             # a tela precisa mostrar que a vigilância parou
            self.erro = str(e)
        self.fim = True

    def estado(self):
        return {"simulacao": self.detector.simulacao, "quadro": self.ultimo, "eventos": self.eventos,
                "erro": self.erro, "fim": self.fim}


def servidor(loja, registro, porta=8765, vivo=None):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def manda(self, codigo, corpo, tipo="application/json"):
            b = corpo if isinstance(corpo, bytes) else json.dumps(corpo, ensure_ascii=False).encode()
            self.send_response(codigo)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)

        def local(self):
            """Só aceita quem abriu o painel neste computador (outro site aberto no navegador não mexe aqui)."""
            ok = {f"{h}:{self.server.server_address[1]}" for h in ("127.0.0.1", "localhost")}
            origem = self.headers.get("Origin")
            if self.headers.get("Host") in ok and (origem is None or origem.removeprefix("http://") in ok):
                return True
            self.manda(403, {"erro": "só neste computador"})
            return False

        def do_GET(self):
            if not self.local():
                return
            if self.path.split("?")[0] == "/":
                return self.manda(200, PAGINA.read_bytes(), "text/html")
            if self.path == "/api/loja":
                return self.manda(200, {
                    "tela": loja.tela, "dias": loja.guardar_dias, "vivo": vivo is not None,
                    "cortes": [loja.regras.corte_suspeito, loja.regras.corte_alerta],
                    "zonas": [{"nome": z.nome, "tipo": z.tipo, "pontos": z.pontos} for z in loja.zonas],
                    "casos": [{"id": k, "titulo": v[0], "erro_conhecido": k in ERRO_CONHECIDO}
                              for k, v in CASOS.items()]})
            if self.path == "/api/alertas":
                return self.manda(200, registro.listar())
            if self.path == "/api/vivo" and vivo:
                return self.manda(200, vivo.estado())
            if self.path.startswith("/api/caso/") and self.path[10:] in CASOS:
                quadros, eventos = rodar_caso(loja, self.path[10:])
                return self.manda(200, {"simulacao": True, "quadros": quadros, "eventos": [ev_json(e) for e in eventos]})
            self.manda(404, {"erro": "não encontrado"})

        def do_POST(self):
            if not self.local():
                return
            try:
                d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 10000)))
                if self.path == "/api/alertas" and d["caso"] in CASOS:
                    # o servidor refaz o caso: a tela não consegue inventar um alerta
                    novos = [registro.abrir(e, True, d["caso"]) for e in rodar_caso(loja, d["caso"])[1]
                             if e.tipo == ALERTA]
                    return self.manda(200, novos)
                if self.path == "/api/conferir":
                    return self.manda(200, registro.responder(d["id"], d["resposta"]))
            except (ValueError, KeyError, TypeError) as e:
                return self.manda(400, {"erro": f"pedido inválido: {e}"})
            self.manda(404, {"erro": "não encontrado"})

    srv = ThreadingHTTPServer(("127.0.0.1", porta), H)
    if vivo:
        threading.Thread(target=vivo.rodar, daemon=True).start()
    parar = threading.Event()

    def faxina():
        while not parar.is_set():
            registro.limpar()
            parar.wait(3600)
    threading.Thread(target=faxina, daemon=True).start()
    srv.parar_faxina = parar.set
    return srv
