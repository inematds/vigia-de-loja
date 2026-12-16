"""Detectores: tudo que tem .simulacao e .quadros() serve. As regras não sabem de onde vêm os pontos.

DetectorUltralytics é o adaptador para câmera ou vídeo (pose + ByteTrack). Ele NÃO vem instalado, NÃO baixa modelo e
ainda NÃO foi testado com imagem real. O import fica dentro da classe, para o resto do kit rodar sem nada disso.
"""
import os
import time
from pathlib import Path

from .simulacao import DetectorSimulado  # noqa: F401  (o outro detector do kit)
from .tipos import Pessoa, Quadro

# posição de cada ponto no formato COCO de 17 pontos, usado pelos modelos de pose
COCO = {"ombro_e": 5, "ombro_d": 6, "cotovelo_e": 7, "cotovelo_d": 8, "punho_e": 9, "punho_d": 10,
        "quadril_e": 11, "quadril_d": 12, "tornozelo_e": 15, "tornozelo_d": 16}


def converter(resultado, tela):
    """Um resultado do Ultralytics -> pessoas no tamanho de tela do loja.json. Sem número de rastreamento, fica de fora."""
    cx, pontos = resultado.boxes, resultado.keypoints
    if cx is None or cx.id is None or pontos is None:
        return ()
    alt, larg = resultado.orig_shape
    ex, ey = tela[0] / larg, tela[1] / alt
    return tuple(
        Pessoa(int(i), (c[0] * ex, c[1] * ey, c[2] * ex, c[3] * ey),
               {n: (k[j][0] * ex, k[j][1] * ey, k[j][2]) for n, j in COCO.items()})
        for i, c, k in zip(cx.id.tolist(), cx.xyxy.tolist(), pontos.data.tolist()))


class DetectorUltralytics:
    simulacao = False

    def __init__(self, fonte, modelo, tela, fps=None):
        if not Path(modelo).is_file():     # sem isto a biblioteca baixaria o modelo sozinha
            raise FileNotFoundError(f"modelo não encontrado: {modelo}. O kit não baixa modelo; veja o README.")
        self.fonte, self.modelo, self.tela, self.fps = fonte, str(modelo), tela, fps

    def quadros(self):
        os.environ["YOLO_AUTOINSTALL"] = "false"     # a biblioteca também não instala pacote sozinha
        try:
            from ultralytics import YOLO
        except ImportError as e:
            raise RuntimeError("falta a biblioteca ultralytics; o kit não instala sozinho (veja o README)") from e
        arquivo = Path(str(self.fonte)).is_file()
        fps = self.fps
        if arquivo and not fps:
            import cv2
            fps = cv2.VideoCapture(str(self.fonte)).get(cv2.CAP_PROP_FPS) or 25
        inicio = time.monotonic()
        for i, r in enumerate(YOLO(self.modelo).track(source=self.fonte, stream=True, persist=True, classes=[0],
                                                      tracker="bytetrack.yaml", verbose=False)):
            # arquivo: tempo do vídeo; câmera: tempo real
            yield Quadro(round(i / fps if arquivo else time.monotonic() - inicio, 3), converter(r, self.tela))
