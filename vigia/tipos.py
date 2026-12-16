"""O contrato entre o detector e as regras. O detector só diz ONDE estão as pessoas; quem interpreta são as regras."""
from dataclasses import dataclass, field

# Pontos do corpo usados pelas regras (os mesmos nomes valem para a simulação e para a câmera).
PONTOS = ("ombro_e", "ombro_d", "cotovelo_e", "cotovelo_d", "punho_e", "punho_d",
          "quadril_e", "quadril_d", "tornozelo_e", "tornozelo_d")


@dataclass(frozen=True)
class Pessoa:
    id: int                                      # número do rastreamento; não identifica ninguém
    caixa: tuple                                 # (x1, y1, x2, y2)
    pontos: dict = field(default_factory=dict)   # nome -> (x, y, confiança de 0 a 1)


@dataclass(frozen=True)
class Quadro:
    t: float                                     # segundos desde o começo
    pessoas: tuple
