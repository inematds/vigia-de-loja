"""Comandos: simular, medir, painel, camera, limpar."""
import argparse
import sys
from pathlib import Path

from .loja import carregar
from .painel import AoVivo, servidor
from .registro import Registro
from .regras import ALERTA, Motor
from .simulacao import CASOS, ERRO_CONHECIDO, DetectorSimulado, planta_serve

RAIZ = Path(__file__).resolve().parent.parent


def simular(loja, casos):
    erros = 0
    print("SIMULAÇÃO: loja desenhada, sem câmera e sem imagem real\n")
    for c in casos:
        titulo, esperado, _ = CASOS[c]
        motor, eventos = Motor(loja), []
        for q in DetectorSimulado(c).quadros():
            eventos += motor.processar(q)
        deu = "ALERTA" if any(e.tipo == ALERTA for e in eventos) else "NORMAL"
        erros += deu != esperado
        marca = "ERRADO" if deu != esperado else "alerta falso conhecido" if c in ERRO_CONHECIDO else "certo"
        print(f"{deu:7} {titulo}  [{marca}]")
        for e in eventos:
            print(f"        {e.t:5.1f} s  pessoa {e.pessoa}  {e.tipo} ({e.zona})  nota {e.nota}")
    print(f"\n{len(casos) - erros} de {len(casos)} casos com o resultado esperado")
    return 1 if erros else 0


def medir(loja, sementes=range(200, 400)):
    """Piora de propósito o que a "câmera" entrega e conta quantas simulações ainda dão o resultado esperado."""
    print("SIMULAÇÃO: isto mede as regras com bonecos, não o acerto em câmera real\n")
    for nome, tremor, falhas in (("leitura boa", 1, 0.03), ("leitura média", 2, 0.05), ("leitura ruim", 3, 0.10)):
        certo, erros = 0, {}
        for caso, (_, esperado, _) in CASOS.items():
            for s in sementes:
                motor, alerta = Motor(loja), False
                for q in DetectorSimulado(caso, s, tremor, falhas).quadros():
                    alerta |= any(e.tipo == ALERTA for e in motor.processar(q))
                if alerta == (esperado == "ALERTA"):
                    certo += 1
                else:
                    erros[caso] = erros.get(caso, 0) + 1
        print(f"{nome} (tremor {tremor} px, {falhas:.0%} dos pontos faltando): {certo} de {len(CASOS) * len(sementes)}",
              erros or "")


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m vigia", description="Vigia de Loja")
    p.add_argument("--loja", default=RAIZ / "loja.json", help="arquivo com as zonas e os ajustes")
    p.add_argument("--dados", default=RAIZ / "dados" / "alertas.jsonl", help="onde fica o registro")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("simular", help="roda os casos da loja simulada")
    s.add_argument("caso", nargs="?", choices=["todos", *CASOS], default="todos")
    sub.add_parser("medir", help="mede as regras com leitura boa, média e ruim")
    s = sub.add_parser("painel", help="abre o painel com a simulação")
    s.add_argument("--porta", type=int, default=8765)
    s = sub.add_parser("camera", help="painel com câmera ou vídeo (ainda não testado com imagem real)")
    s.add_argument("--fonte", required=True, help="arquivo de vídeo, endereço da câmera ou número da webcam")
    s.add_argument("--modelo", required=True, help="arquivo do modelo de pose que você já tem")
    s.add_argument("--porta", type=int, default=8765)
    sub.add_parser("limpar", help="apaga agora o que passou do prazo")
    a = p.parse_args(argv)
    try:
        loja = carregar(a.loja)
    except (OSError, ValueError) as e:
        sys.exit(f"loja.json com problema: {e}")
    if a.cmd in ("simular", "medir", "painel") and not planta_serve(loja):
        sys.exit("Os bonecos da simulação só sabem andar na planta de exemplo. As zonas da sua loja servem para o modo "
                 "camera. Para simular, use o loja.json original do kit.")
    if a.cmd == "simular":
        return simular(loja, list(CASOS) if a.caso == "todos" else [a.caso])
    if a.cmd == "medir":
        return medir(loja)
    reg = Registro(a.dados, loja.guardar_dias)
    if a.cmd == "limpar":
        print(f"apagados: {reg.limpar()} (prazo: {loja.guardar_dias} dias)")
        return 0
    vivo = None
    if a.cmd == "camera":
        from .detector import DetectorUltralytics
        fonte = int(a.fonte) if a.fonte.isdigit() else a.fonte
        try:
            vivo = AoVivo(loja, DetectorUltralytics(fonte, a.modelo, loja.tela), reg, "camera")
        except FileNotFoundError as e:
            sys.exit(str(e))
    try:
        srv = servidor(loja, reg, a.porta, vivo)
    except OSError as e:
        sys.exit(f"não deu para abrir a porta {a.porta} ({e}); tente --porta 8766")
    print(f"Painel: http://127.0.0.1:{srv.server_address[1]}  (Ctrl+C para parar)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
