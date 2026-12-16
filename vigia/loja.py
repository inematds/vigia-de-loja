"""Lê e confere o loja.json: tamanho da tela, zonas e ajustes das regras."""
import json
from dataclasses import dataclass, fields
from pathlib import Path

TIPOS = ("prateleira", "caixa", "saida", "equipe")


@dataclass(frozen=True)
class Regras:
    """Ajustes. Tempos em segundos; distâncias em "troncos" (do ombro ao quadril), para valer perto e longe da câmera."""
    confianca: float = 0.4            # ponto do corpo com menos que isto é ignorado
    folga: float = 0.35               # falha curta do detector que não interrompe um gesto
    alcance: float = 0.6              # quanto o punho se afasta do quadril para contar como braço esticado
    tempo_prateleira: float = 0.5     # mão na prateleira
    tempo_corpo: float = 0.6          # mão na frente do tronco
    janela_esconder: float = 8.0      # da prateleira ao corpo
    janela_devolver: float = 2.5      # do corpo de volta à prateleira
    tempo_caixa: float = 3.0          # parado na zona do caixa
    tempo_saida: float = 0.3
    tempo_equipe: float = 1.0
    nota_pegou: float = 20
    nota_escondeu: float = 65
    nota_saiu: float = 35             # somada à nota que ainda restar
    corte_suspeito: float = 50
    corte_alerta: float = 70
    meia_vida: float = 300            # a nota cai pela metade a cada 5 minutos
    esquecer: float = 600             # pessoa que sumiu da imagem há este tempo sai da memória


@dataclass(frozen=True)
class Zona:
    nome: str
    tipo: str
    pontos: tuple


@dataclass(frozen=True)
class Loja:
    tela: tuple
    zonas: tuple
    regras: Regras
    guardar_dias: int


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def montar(d):
    tela = d.get("tela")
    if not (isinstance(tela, list) and len(tela) == 2 and all(_num(v) and v > 0 for v in tela)):
        raise ValueError('"tela" precisa ser [largura, altura]')
    zonas = []
    for z in d.get("zonas", []):
        nome, tipo, pts = z.get("nome"), z.get("tipo"), z.get("pontos")
        if tipo not in TIPOS:
            raise ValueError(f'zona "{nome}": tipo "{tipo}" não existe (use {", ".join(TIPOS)})')
        if not isinstance(pts, list) or len(pts) < 3 or not all(
                isinstance(p, list) and len(p) == 2 and _num(p[0]) and _num(p[1]) for p in pts):
            raise ValueError(f'zona "{nome}": precisa de pelo menos 3 pontos [x, y]')
        zonas.append(Zona(str(nome), tipo, tuple(tuple(p) for p in pts)))
    faltam = [t for t in ("prateleira", "caixa", "saida") if t not in {z.tipo for z in zonas}]
    if faltam:
        raise ValueError("faltam zonas do tipo: " + ", ".join(faltam))
    ajustes = d.get("regras", {})
    errados = set(ajustes) - {f.name for f in fields(Regras)}
    if errados:
        raise ValueError("ajuste desconhecido em regras: " + ", ".join(sorted(errados)))
    if not all(_num(v) and v > 0 for v in ajustes.values()):
        raise ValueError("todo ajuste em regras precisa ser um número maior que zero")
    dias = d.get("guardar_dias", 7)
    if not isinstance(dias, int) or isinstance(dias, bool) or dias < 1:
        raise ValueError('"guardar_dias" precisa ser um número inteiro, 1 ou mais')
    return Loja(tuple(tela), tuple(zonas), Regras(**ajustes), dias)


def carregar(caminho):
    return montar(json.loads(Path(caminho).read_text(encoding="utf-8")))
