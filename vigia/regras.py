"""As regras: de onde estão as mãos e os pés até a cadeia pegar -> esconder -> sair sem passar no caixa.

Sem arquivo, sem rede, sem relógio: o tempo vem no quadro. O mesmo vídeo dá sempre o mesmo resultado.
A câmera não vê o produto. "Pegou" aqui é "a mão foi à prateleira"; "escondeu" é "a mão ficou junto ao tronco".
Por isso o alerta é um pedido de conferência, nunca uma acusação.
"""
from dataclasses import dataclass, field
from math import dist

PEGOU, ESCONDEU, DEVOLVEU, CAIXA, EQUIPE, SAIU, ALERTA = (
    "pegou", "escondeu", "devolveu", "passou_no_caixa", "equipe", "saiu", "alerta")
NORMAL, SUSPEITO, NIVEL_ALERTA = "NORMAL", "SUSPEITO", "ALERTA"


@dataclass(frozen=True)
class Evento:
    t: float
    pessoa: int
    tipo: str
    zona: str
    nota: int
    cadeia: tuple = ()     # só no alerta: os passos que levaram até ele


def dentro(ponto, poligono):
    """O ponto está dentro do polígono? (conta quantas bordas uma linha horizontal cruza)"""
    x, y = ponto
    r, j = False, len(poligono) - 1
    for i, (xi, yi) in enumerate(poligono):
        xj, yj = poligono[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            r = not r
        j = i
    return r


class Continuo:
    """Há quanto tempo algo acontece sem parar, perdoando falhas curtas do detector."""

    def __init__(self, folga):
        self.folga, self.dur, self.parado, self.zona = folga, 0.0, 0.0, None

    def passo(self, zona, dt):
        if dt > self.folga:               # câmera travada não vira gesto longo: começa de novo
            self.dur, self.parado, self.zona = 0.0, 0.0, None
            dt = 0.0
        if zona:
            if self.zona and zona != self.zona:
                self.dur = 0.0
            self.dur += dt + self.parado  # a falha curta conta como parte do gesto
            self.parado, self.zona = 0.0, zona
        elif self.zona:
            self.parado += dt
            if self.parado >= self.folga:
                self.dur, self.parado, self.zona = 0.0, 0.0, None
        return self.dur


@dataclass
class Estado:
    t: float
    tempos: dict
    nota: float = 0.0
    equipe: bool = False
    tocando: bool = False
    no_corpo: bool = False
    no_caixa: bool = False
    na_saida: bool = False
    alertou: bool = False
    em_mao: bool = False              # foi à prateleira e ainda não escondeu, devolveu nem pagou
    toque: float = None               # último toque na prateleira que ainda pode virar "escondeu"
    do_corpo: float = None            # última vez que a mão saiu do corpo sem ter vindo da prateleira
    escondidos: int = 0
    cadeia: list = field(default_factory=list)


class Motor:
    def __init__(self, loja):
        self.loja, self.r, self.pessoas = loja, loja.regras, {}

    def _zona(self, ponto, tipo):
        return next((z.nome for z in self.loja.zonas if z.tipo == tipo and dentro(ponto, z.pontos)), None)

    def _leitura(self, p):
        """Da pessoa para três respostas: onde estão os pés, que prateleira a mão toca, se a mão está no tronco."""
        pt = {n: v[:2] for n, v in p.pontos.items() if v[2] >= self.r.confianca}
        torn = [pt[n] for n in ("tornozelo_e", "tornozelo_d") if n in pt]
        pes = (tuple(sum(c) / len(torn) for c in zip(*torn)) if torn
               else ((p.caixa[0] + p.caixa[2]) / 2, p.caixa[3]))
        nomes = ("ombro_e", "ombro_d", "quadril_e", "quadril_d")
        if not all(n in pt for n in nomes):
            return pes, None, None
        oe, od, qe, qd = (pt[n] for n in nomes)
        tronco = dist(((oe[0] + od[0]) / 2, (oe[1] + od[1]) / 2), ((qe[0] + qd[0]) / 2, (qe[1] + qd[1]) / 2))
        if tronco < 1:
            return pes, None, None
        prateleira = corpo = None
        for lado, quadril in (("e", qe), ("d", qd)):
            punho = pt.get("punho_" + lado)
            if not punho:
                continue
            if dist(punho, quadril) >= self.r.alcance * tronco:
                prateleira = prateleira or self._zona(punho, "prateleira")
            if dentro(punho, (oe, od, qd, qe)):
                corpo = "corpo"
        return pes, prateleira, corpo

    def processar(self, quadro):
        ev = []
        for p in quadro.pessoas:
            s = self.pessoas.get(p.id)
            if s is None:
                s = self.pessoas[p.id] = Estado(quadro.t, {k: Continuo(self.r.folga) for k in
                                                           ("prateleira", "corpo", "caixa", "saida", "equipe")})
            self._pessoa(p, s, quadro.t, ev)
        for i in [i for i, s in self.pessoas.items() if quadro.t - s.t > self.r.esquecer]:
            del self.pessoas[i]
        return ev

    def _pessoa(self, p, s, t, ev):
        r = self.r
        dt = max(0.0, t - s.t)
        s.t = max(s.t, t)
        s.nota *= 0.5 ** (dt / r.meia_vida)
        pes, prat, corpo = self._leitura(p)

        def anota(tipo, zona, cadeia=()):
            ev.append(Evento(round(t, 2), p.id, tipo, zona, round(s.nota), tuple(cadeia)))
            if tipo in (PEGOU, ESCONDEU, SAIU):
                s.cadeia.append({"passo": tipo, "t": round(t, 2), "zona": zona})

        def zera():
            s.nota, s.em_mao, s.toque, s.do_corpo, s.escondidos, s.cadeia = 0.0, False, None, None, 0, []

        if s.equipe:
            return
        z = self._zona(pes, "equipe")
        if s.tempos["equipe"].passo(z, dt) >= r.tempo_equipe:
            s.equipe = True               # pela ZONA em que a pessoa entrou, nunca por roupa ou aparência
            zera()
            return anota(EQUIPE, z)

        # mão na prateleira
        tp = s.tempos["prateleira"]
        if tp.passo(prat, dt) >= r.tempo_prateleira and not s.tocando:
            s.tocando, s.alertou = True, False
            if s.escondidos and s.do_corpo is not None and t - s.do_corpo <= r.janela_devolver + r.tempo_prateleira:
                s.escondidos -= 1
                s.do_corpo = None
                if not s.escondidos:
                    zera()
                anota(DEVOLVEU, tp.zona)
            elif s.em_mao and not s.escondidos:
                zera()
                anota(DEVOLVEU, tp.zona)
            else:
                s.em_mao, s.nota = True, max(s.nota, r.nota_pegou)
                anota(PEGOU, tp.zona)
        elif tp.dur == 0 and s.tocando:
            s.tocando = False
        if s.tocando:
            s.toque = t                   # mesmo depois de "devolveu": a pessoa pode ter trocado de produto

        # mão junto ao tronco
        tc = s.tempos["corpo"]
        if tc.passo(corpo, dt) >= r.tempo_corpo and not s.no_corpo:
            s.no_corpo = True
            if s.toque is not None and t - s.toque <= r.janela_esconder:
                s.escondidos, s.toque, s.em_mao = s.escondidos + 1, None, False
                s.nota = max(s.nota, r.nota_escondeu)
                anota(ESCONDEU, "junto ao corpo")
            else:
                s.do_corpo = t
        elif tc.dur == 0 and s.no_corpo:
            s.no_corpo = False
        if s.no_corpo and s.do_corpo is not None:
            s.do_corpo = t

        # caixa
        z = self._zona(pes, "caixa")
        if s.tempos["caixa"].passo(z, dt) >= r.tempo_caixa:
            if not s.no_caixa and (s.em_mao or s.escondidos):
                zera()
                anota(CAIXA, z)
            s.no_caixa = True
        elif not z:
            s.no_caixa = False

        # saída
        z = self._zona(pes, "saida")
        if s.tempos["saida"].passo(z, dt) >= r.tempo_saida:
            if not s.na_saida and s.escondidos:
                s.nota = min(100.0, s.nota + r.nota_saiu)
                anota(SAIU, z)
                if s.nota >= r.corte_alerta:
                    s.alertou = True
                    anota(ALERTA, z, s.cadeia)
                s.escondidos, s.em_mao, s.toque, s.cadeia = 0, False, None, []
                if not s.alertou:
                    s.nota = 0.0          # sinal velho demais: não vira alerta
            s.na_saida = True
        elif not z:
            s.na_saida = False

    def situacao(self, id_):
        """(nota de 0 a 100, nível) da pessoa agora."""
        s = self.pessoas.get(id_)
        if s is None:
            return 0, NORMAL
        nivel = NIVEL_ALERTA if s.alertou else SUSPEITO if s.nota >= self.r.corte_suspeito else NORMAL
        return round(s.nota), nivel
