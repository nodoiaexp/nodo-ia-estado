"""Índice local de empresas con sitio web, sacado de Wikidata (CC0). Lo arma tools/build_index.py."""
import sqlite3
from pathlib import Path

from .names import core
from .sources import Candidate
from .web import clean_url

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "index.sqlite"
SCHEMA = """
CREATE TABLE IF NOT EXISTS company (qid TEXT, country TEXT, url TEXT, PRIMARY KEY (qid, country, url)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS name (key TEXT, qid TEXT, name TEXT, PRIMARY KEY (key, qid)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS done (step TEXT PRIMARY KEY) WITHOUT ROWID;
"""


def key(name: str) -> str:
    """Clave de búsqueda: nombre sin forma legal, acentos ni espacios."""
    return "".join(core(name))


class Index:
    def __init__(self, path=DEFAULT_PATH):
        # Solo lectura: si falta el archivo debe fallar al arrancar, no dar cero resultados
        self.db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        if not self.db.execute("SELECT 1 FROM name LIMIT 1").fetchone():
            raise ValueError("empty index")

    def lookup(self, name: str, country: str | None, limit: int = 8) -> list[Candidate]:
        rows = self.db.execute(
            "SELECT c.qid, n.name, c.country, c.url FROM name n JOIN company c USING (qid) WHERE n.key = ? "
            "ORDER BY c.country IS NOT ?, c.qid, c.url", (key(name), country))
        found = {}
        for qid, label, where, url in rows:
            if qid not in found and clean_url(url):
                found[qid] = Candidate(clean_url(url), "wikidata", label, 1.0,
                                       f"https://www.wikidata.org/wiki/{qid}", country=where or None)
        return list(found.values())[:limit]
