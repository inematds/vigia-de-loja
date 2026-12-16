"""SIMULAÇÃO: uma loja desenhada, com bonecos. Nenhuma imagem real, nenhum modelo de IA.

Este arquivo entrega só o que uma câmera entregaria: por quadro, o número, a caixa e os pontos do corpo de cada boneco.
Ele NÃO conta às regras o que o boneco fez. As regras descobrem sozinhas, com tremor e pontos faltando.
"""
import random
from dataclasses import replace
from math import dist

from .loja import Regras
from .regras import ALERTA, Motor
from .tipos import Pessoa, Quadro

FPS = 10
PASSO = 13            # pixels andados por quadro
PERNA, TRONCO = 38, 34

SAIDA, CAIXA, FUNDO, MEIO, EQUIPE = (75, 500), (800, 500), (430, 188), (470, 426), (850, 190)


def _corpo(x, y, mao, passo):
    """Pontos do corpo de um boneco em pé, com os pés em (x, y)."""
    q, o = y - PERNA, y - PERNA - TRONCO
    b = 3 * (1 if passo % 6 < 3 else -1) if passo else 0
    solto = (x + 13, q + 7)
    direita = {"solta": solto, "carrega": (x + 25, q - 4), "corpo": (x + 2, q - 10)}.get(mao, mao)
    return {"ombro_e": (x - 10, o), "ombro_d": (x + 10, o), "quadril_e": (x - 7, q), "quadril_d": (x + 7, q),
            "punho_e": (x - 13 - b, q + 7), "punho_d": direita,
            "cotovelo_e": (x - 14, o + 20), "cotovelo_d": ((x + 10 + direita[0]) / 2 + 3, (o + direita[1]) / 2 + 3),
            "tornozelo_e": (x - 6 + b, y), "tornozelo_d": (x + 6 - b, y)}


def _ator(inicio, roteiro):
    """Transforma o roteiro em uma lista de corpos, um por quadro."""
    (x, y), mao, saida = inicio, "solta", []
    for acao, valor in roteiro:
        if acao == "mao":
            mao = valor
        elif acao == "anda":
            n = max(1, round(dist((x, y), valor) / PASSO))
            x0, y0 = x, y
            for i in range(1, n + 1):
                x, y = x0 + (valor[0] - x0) * i / n, y0 + (valor[1] - y0) * i / n
                saida.append(_corpo(x, y, mao, i))
        elif acao == "espera":
            saida += [_corpo(x, y, mao, 0)] * round(valor * FPS)
        elif acao == "prateleira":        # braço esticado até a prateleira logo acima
            saida += [_corpo(x, y, (x + 14, y - 97), 0)] * round(valor * FPS)
        elif acao == "corpo":
            saida += [_corpo(x, y, "corpo", 0)] * round(valor * FPS)
    return saida


ENTRA = [("anda", (200, 400)), ("anda", FUNDO), ("espera", 1)]
PEGA = [("prateleira", 1.2), ("mao", "carrega"), ("espera", 1)]
ESCONDE = [("corpo", 1.2), ("mao", "solta"), ("espera", 0.8)]
VAI_EMBORA = [("anda", (200, 400)), ("anda", SAIDA), ("espera", 1)]
PAGA = [("anda", (680, 300)), ("anda", CAIXA), ("espera", 4.5)]
DO_CAIXA = [("anda", (400, 520)), ("anda", SAIDA), ("espera", 1)]

# id -> (título, o que deve acontecer, roteiros)
CASOS = {
    "normal": ("Olhou e foi embora", "NORMAL",
               [(SAIDA, ENTRA + [("espera", 2)] + VAI_EMBORA)]),
    "pegou_pagou": ("Pegou e pagou", "NORMAL",
                    [(SAIDA, ENTRA + PEGA + PAGA + DO_CAIXA)]),
    "pegou_devolveu": ("Pegou e devolveu", "NORMAL",
                       [(SAIDA, ENTRA + PEGA + [("espera", 1), ("prateleira", 1), ("mao", "solta"), ("espera", 1)]
                         + VAI_EMBORA)]),
    "pegou_escondeu_saiu": ("Pegou, escondeu e saiu", "ALERTA",
                            [(SAIDA, ENTRA + PEGA + ESCONDE + VAI_EMBORA)]),
    "equipe_repondo": ("Equipe repondo produtos", "NORMAL",
                       [(EQUIPE, [("espera", 1.5), ("anda", FUNDO)] + (PEGA + ESCONDE) * 2 + VAI_EMBORA)]),
    "escondeu_pagou": ("Guardou no bolso, mas pagou", "NORMAL",
                       [(SAIDA, ENTRA + PEGA + ESCONDE + PAGA + DO_CAIXA)]),
    "escondeu_devolveu": ("Guardou, desistiu e devolveu", "NORMAL",
                          [(SAIDA, ENTRA + PEGA + ESCONDE + [("corpo", 1), ("prateleira", 1), ("mao", "solta"),
                                                             ("espera", 1)] + VAI_EMBORA)]),
    "celular_no_bolso": ("Mexeu na prateleira e guardou o celular", "ALERTA",
                         [(SAIDA, ENTRA + [("prateleira", 1), ("mao", "solta"), ("espera", 1.5)] + ESCONDE
                           + VAI_EMBORA)]),
}
ERRO_CONHECIDO = {"celular_no_bolso"}     # alerta falso que as regras dão mesmo; está aqui para ninguém esquecer


class DetectorSimulado:
    simulacao = True

    def __init__(self, caso, semente=1, tremor=1.0, falhas=0.03):
        if caso not in CASOS:
            raise ValueError(f'caso "{caso}" não existe (use {", ".join(CASOS)})')
        self.caso, self.semente, self.tremor, self.falhas = caso, semente, tremor, falhas

    def quadros(self):
        rnd = random.Random(f"{self.caso}-{self.semente}")
        atores = [_ator(*a) for a in CASOS[self.caso][2]]
        for i in range(max(map(len, atores))):
            pessoas = []
            for n, corpos in enumerate(atores, 1):
                if i >= len(corpos):
                    continue
                pts = {k: (x + rnd.gauss(0, self.tremor), y + rnd.gauss(0, self.tremor),
                           0.1 if rnd.random() < self.falhas else 0.9) for k, (x, y) in corpos[i].items()}
                xs, ys = [v[0] for v in pts.values()], [v[1] for v in pts.values()]
                pessoas.append(Pessoa(n, (min(xs), min(ys) - 24, max(xs), max(ys) + 4), pts))
            yield Quadro(round(i / FPS, 2), tuple(pessoas))


def planta_serve(loja):
    """Os bonecos andam por caminhos fixos. Com outras zonas eles erram o lugar, e o resultado não vale nada.

    Roda os casos sem tremor e com os ajustes de fábrica: se algum sai diferente do esperado, a planta é outra.
    """
    for caso, (_, esperado, _) in CASOS.items():
        motor, alerta = Motor(replace(loja, regras=Regras())), False
        for q in DetectorSimulado(caso, tremor=0, falhas=0).quadros():
            alerta |= any(e.tipo == ALERTA for e in motor.processar(q))
        if alerta != (esperado == "ALERTA"):
            return False
    return True
