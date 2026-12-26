"""Descarga de Wikidata (CC0) las empresas con sitio web y arma data/index.sqlite.

Uso: CONTACT=correo-o-pagina python -m tools.build_index [--minutes 50]
Se puede interrumpir: al repetir el comando sigue donde quedó. Hace una consulta a la vez, con pausas.
"""
import argparse
import csv
import io
import os
import sqlite3
import sys
import time

import httpx

from src.index import DEFAULT_PATH, SCHEMA, key

ENDPOINT = "https://query.wikidata.org/sparql"
PROPS = ("P1454", "P452", "P414", "P1128")   # forma legal, sector, bolsa, empleados: propias de empresas
LANGS = ("mul", "en", "es", "fr", "de", "it", "pt", "nl", "nb", "fi", "sv", "da", "pl", "cs", "tr")
SLICE, BATCH, PAUSE = 50_000, 300, 1.0   # filas por tramo, empresas por consulta de nombres, segundos


COUNTRIES = "SELECT ?k ?iso WHERE { ?k wdt:P297 ?iso }"


def count_query(prop: str) -> str:
    return f"SELECT (COUNT(*) AS ?n) WHERE {{ ?c wdt:{prop} ?x }}"


def sites_query(prop: str, offset: int) -> str:
    """Un tramo de la propiedad, con su sitio y país; sin empresas disueltas ni personas."""
    return (f'SELECT ?c ?k ?url WHERE {{ hint:Query hint:optimizer "None". '
            f"SERVICE bd:slice {{ ?c wdt:{prop} ?x . bd:serviceParam bd:slice.offset {offset} . "
            f"bd:serviceParam bd:slice.limit {SLICE} . }} ?c wdt:P856 ?url . OPTIONAL {{ ?c wdt:P17 ?k }} "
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


def build(db: sqlite3.Connection, client: httpx.Client, deadline: float, sleep=time.sleep) -> bool:
    """Devuelve True si terminó todo. Cada paso se confirma por separado."""
    db.executescript(SCHEMA)
    finished = {step for (step,) in db.execute("SELECT step FROM done WHERE step LIKE 'P%'")}
    try:
        iso = {k.rsplit("/", 1)[1]: code for k, code in ask(client, COUNTRIES, deadline, sleep)}
        for prop in PROPS:
            total = int(ask(client, count_query(prop), deadline, sleep)[0][0])
            for offset in range(0, total, SLICE):
                step = f"{prop}:{offset}"
                if step in finished:
                    continue
                rows = ask(client, sites_query(prop, offset), deadline, sleep)
                with db:
                    db.executemany("INSERT OR IGNORE INTO company VALUES (?, ?, ?)",
                                   [(c.rsplit("/", 1)[1], iso.get(k.rsplit("/", 1)[-1], ""), url) for c, k, url in rows])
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
    parser.add_argument("--minutes", type=float, default=50)
    parser.add_argument("--output", default=str(DEFAULT_PATH))
    args = parser.parse_args()
    contact = os.environ.get("CONTACT")
    if not contact:  # la política de robots de Wikimedia pide un contacto
        sys.exit("Falta CONTACT: correo o página de contacto para Wikidata.")
    agent = f"CompanyWebsiteFinder-index/0.1 ({contact}; sequential monthly open-data index build)"
    DEFAULT_PATH.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(args.output)
    with httpx.Client(headers={"User-Agent": agent}) as client:
        complete = build(db, client, time.monotonic() + args.minutes * 60)
    for table in ("company", "name"):
        print(table, db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
    if not complete:
        sys.exit("Incompleto: repite el comando para continuar.")


if __name__ == "__main__":
    main()
