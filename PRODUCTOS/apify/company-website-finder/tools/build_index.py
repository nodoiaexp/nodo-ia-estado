"""Descarga de Wikidata (CC0) las empresas con sitio web y arma data/index.sqlite.

Uso: python -m tools.build_index [--countries NO,FI,DE] [--minutes 50]
Se puede interrumpir: al repetir el comando sigue donde quedó. Hace una consulta a la vez, con pausas.
"""
import argparse
import csv
import io
import sqlite3
import sys
import time

import httpx

from src.index import DEFAULT_PATH, SCHEMA, key
from src.sources import COUNTRIES

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "CompanyWebsiteFinder-index/0.1 (sequential monthly open-data index build)"
PROPS = ("P1454", "P452", "P414", "P1128")   # forma legal, sector, bolsa, empleados: propias de empresas
LANGS = ("mul", "en", "es", "fr", "de", "it", "pt", "nl", "nb", "fi", "sv", "da", "pl", "cs", "tr")
BATCH, PAUSE = 300, 1.5


def sites_query(country_qid: str, prop: str) -> str:
    return (f"SELECT DISTINCT ?c ?url WHERE {{ ?c wdt:P17 wd:{country_qid}; wdt:{prop} []; wdt:P856 ?url. "
            f"FILTER NOT EXISTS {{ ?c wdt:P576 [] }} FILTER NOT EXISTS {{ ?c wdt:P31 wd:Q5 }} }}")


def names_query(qids: list[str]) -> str:
    langs = ",".join(f'"{lang}"' for lang in LANGS)
    return (f"SELECT DISTINCT ?c ?n WHERE {{ VALUES ?c {{ {' '.join('wd:' + q for q in qids)} }} "
            f"?c rdfs:label|skos:altLabel ?n. FILTER(LANG(?n) IN ({langs})) }}")


def ask(client: httpx.Client, query: str, deadline: float, sleep=time.sleep) -> list[list[str]]:
    """Una consulta con reintentos; respeta Retry-After y nunca espera más allá del límite de tiempo."""
    for attempt in range(5):
        wait = 5 * 2 ** attempt
        try:
            response = client.post(ENDPOINT, data={"query": query}, headers={"Accept": "text/csv"}, timeout=70)
            # El servicio puede cortar a medias con estado 200: el error viene pegado al CSV
            if response.status_code == 200 and "TimeoutException" not in response.text[-5000:]:
                sleep(PAUSE)
                return list(csv.reader(io.StringIO(response.text)))[1:]
            if response.status_code in (400, 403):
                raise SystemExit(f"Wikidata rechazó la consulta: HTTP {response.status_code}")
            if response.headers.get("retry-after", "").isdigit():
                wait = max(wait, int(response.headers["retry-after"]))
        except httpx.HTTPError:
            pass
        if time.monotonic() + wait > deadline:
            break
        sleep(wait)
    raise TimeoutError


def build(db: sqlite3.Connection, client: httpx.Client, countries: list[str], deadline: float, sleep=time.sleep) -> bool:
    """Devuelve True si terminó todo. Cada paso se confirma por separado."""
    db.executescript(SCHEMA)
    qid_of = {iso: qid for qid, iso in COUNTRIES.items()}
    try:
        for iso in countries:
            for prop in PROPS:
                step = f"{iso}:{prop}"
                if db.execute("SELECT 1 FROM done WHERE step = ?", (step,)).fetchone():
                    continue
                rows = ask(client, sites_query(qid_of[iso], prop), deadline, sleep)
                with db:
                    db.executemany("INSERT OR IGNORE INTO company VALUES (?, ?, ?)",
                                   [(c.rsplit("/", 1)[1], iso, url) for c, url in rows])
                    db.execute("INSERT INTO done VALUES (?)", (step,))
                print(step, len(rows), flush=True)
        while True:
            qids = [q for (q,) in db.execute(
                "SELECT DISTINCT qid FROM company WHERE qid NOT IN (SELECT step FROM done) LIMIT ?", (BATCH,))]
            if not qids:
                return True
            rows = ask(client, names_query(qids), deadline, sleep)
            with db:
                db.executemany("INSERT OR IGNORE INTO name VALUES (?, ?, ?)",
                               [(key(n), c.rsplit("/", 1)[1], n) for c, n in rows if key(n)])
                db.executemany("INSERT INTO done VALUES (?)", [(q,) for q in qids])
            if time.monotonic() > deadline:
                return False
    except TimeoutError:
        return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--countries", default=",".join(COUNTRIES.values()))
    parser.add_argument("--minutes", type=float, default=50)
    parser.add_argument("--output", default=str(DEFAULT_PATH))
    args = parser.parse_args()
    DEFAULT_PATH.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(args.output)
    with httpx.Client(headers={"User-Agent": USER_AGENT}) as client:
        complete = build(db, client, args.countries.upper().split(","), time.monotonic() + args.minutes * 60)
    for table in ("company", "name"):
        print(table, db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
    if not complete:
        sys.exit("Incompleto: repite el comando para continuar.")


if __name__ == "__main__":
    main()
