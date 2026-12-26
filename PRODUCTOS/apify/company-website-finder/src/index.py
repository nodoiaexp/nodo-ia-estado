"""Índice local de empresas con sitio web, sacado de Wikidata (CC0). Lo arma tools/build_index.py."""
import sqlite3
from pathlib import Path

from .names import core
from .sources import Candidate
from .web import PLATFORMS, clean_url, domain_of, registrable, site_rank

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
        groups: dict[str, list] = {}
        for qid, label, where, url in rows:
            url = clean_url(url)
            if url and registrable(domain_of(url)) not in PLATFORMS:
                groups.setdefault(qid, []).append((label, where, url))
        found = []
        for qid, options in groups.items():
            label, where, _ = options[0]   # la consulta ya pone primero el país pedido
            url = min((o[2] for o in options), key=lambda u: site_rank(u, country or where))
            found.append(Candidate(url, "wikidata", label, 1.0, f"https://www.wikidata.org/wiki/{qid}",
                                   country=where or None))
        return found[:limit]
