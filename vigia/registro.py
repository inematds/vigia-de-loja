"""Registro dos alertas: um arquivo de texto, sem imagem e sem nome, que se apaga sozinho depois do prazo."""
import json
import os
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

RESPOSTAS = ("nada_de_errado", "merece_atencao")


def agora_utc():
    return datetime.now(timezone.utc)


class Registro:
    def __init__(self, caminho, dias, relogio=agora_utc):
        self.arq, self.dias, self.relogio, self.trava = Path(caminho), dias, relogio, threading.RLock()

    def _ler(self):
        """Linha estragada é descartada: sem data legível não daria para cumprir o prazo."""
        bons = []
        for linha in self.arq.read_text(encoding="utf-8").splitlines() if self.arq.exists() else []:
            try:
                a = json.loads(linha)
                datetime.fromisoformat(a["quando"]).astimezone()
                bons.append(a)
            except (ValueError, KeyError, TypeError):
                pass
        return bons

    def _gravar(self, alertas):
        self.arq.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.arq.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in alertas), encoding="utf-8")
        os.replace(tmp, self.arq)

    def limpar(self):
        """Apaga o que passou do prazo. Devolve quantos saíram."""
        with self.trava:
            todos = self._ler()
            limite = self.relogio() - timedelta(days=self.dias)
            ficam = [a for a in todos if datetime.fromisoformat(a["quando"]) > limite]
            if self.arq.exists():
                self._gravar(ficam)
            return len(todos) - len(ficam)

    def abrir(self, evento, simulacao, origem):
        with self.trava:
            self.limpar()
            a = {"id": uuid.uuid4().hex[:12], "quando": self.relogio().isoformat(timespec="seconds"),
                 "simulacao": bool(simulacao), "origem": origem, "pessoa": evento.pessoa, "t": evento.t,
                 "nota": evento.nota, "cadeia": list(evento.cadeia), "estado": "aguardando_conferencia",
                 "conferido_em": None}
            self._gravar(self._ler() + [a])
            return a

    def listar(self):
        with self.trava:
            self.limpar()
            return self._ler()[::-1]

    def responder(self, id_, resposta):
        if resposta not in RESPOSTAS:
            raise ValueError("resposta precisa ser " + " ou ".join(RESPOSTAS))
        with self.trava:
            todos = self._ler()
            for a in todos:
                if a["id"] == id_:
                    a["estado"], a["conferido_em"] = resposta, self.relogio().isoformat(timespec="seconds")
                    self._gravar(todos)
                    return a
        raise KeyError(id_)
