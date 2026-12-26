"""Sube el Actor a Apify como privado, lo construye y corre la lista de prueba.

Uso: APIFY_TOKEN en el entorno; python -m tools.deploy [--only-test]
No publica ni pone precio. No imprime la clave. Los datos (índice) van dentro de la imagen.
"""
import argparse
import csv
import io
import json
import os
import sys
import zipfile
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from apify_client import ApifyClient

ROOT = Path(__file__).resolve().parent.parent
SHIPPED = (".actor", "src", "data/index.sqlite", "requirements.txt", "README.md")


def package() -> bytes:
    """Zip con lo que necesita la imagen, y nada más."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for item in SHIPPED:
            path = ROOT / item
            files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
            if not files:
                sys.exit(f"Falta {item}")
            for file in files:
                if "__pycache__" not in file.parts:
                    archive.write(file, file.relative_to(ROOT))
    return buffer.getvalue()


def deploy(client: ApifyClient, config: dict) -> str:
    actor = client.actor(f"{client.user().get().username}/{config['name']}")
    found = actor.get()
    actor_id = found.id if found else client.actors().create(
        name=config["name"], title=config["title"], description=config["description"], is_public=False,
        default_run_memory_mbytes=config["minMemoryMbytes"], default_run_build="latest").id
    actor = client.actor(actor_id)
    store = client.key_value_store(client.key_value_stores().get_or_create(name="nodo-deployments").id)
    record = f"{config['name']}-{config['version']}.zip"
    store.set_record(record, package(), content_type="application/zip")
    source = {"source_type": "TARBALL", "tarball_url": store.get_record_public_url(record), "build_tag": "latest"}
    if any(v.version_number == config["version"] for v in actor.versions().list().items):
        actor.version(config["version"]).update(**source)
    else:
        actor.versions().create(version_number=config["version"], **source)
    build = client.build(actor.build(version_number=config["version"]).id).wait_for_finish(
        wait_duration=timedelta(minutes=10))
    print("Construcción:", build.status if build else "sin terminar")
    if not build or build.status != "SUCCEEDED":
        sys.exit(1)
    return actor_id


def benchmark(client: ApifyClient, actor_id: str, filename: str) -> None:
    print("##", filename)
    with open(ROOT / "tests" / filename, encoding="utf-8") as file:
        expected = {row["company"]: row["domains"].split() for row in csv.DictReader(file)}
    run = client.actor(actor_id).call(run_input={"companies": list(expected)}, memory_mbytes=256,
                                      run_timeout=timedelta(minutes=10), max_total_charge_usd=Decimal("0.24"),
                                      wait_duration=timedelta(minutes=12), logger=None)
    right = wrong = missed = 0
    for row in client.dataset(run.default_dataset_id).iterate_items():
        good = row["domain"] in expected[row["input"]] if row["found"] else None
        right, wrong = right + (good is True), wrong + (good is False)
        missed += good is None and bool(expected[row["input"]])
        if good is not True:
            print("REVISAR" if good is False else "sin sitio", row["input"], row["domain"], row["alternatives"], row["flags"])
    print(f"Estado {run.status}: {right} correctos, {wrong} distintos a lo esperado, {missed} no encontrados")
    print("Costo US$", run.usage_total_usd, "| segundos", run.stats.run_time_secs)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only-test", action="store_true")
    args = parser.parse_args()
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    config = json.loads((ROOT / ".actor" / "actor.json").read_text())
    if args.only_test:
        actor_id = client.actor(f"{client.user().get().username}/{config['name']}").get().id
    else:
        actor_id = deploy(client, config)
    for filename in ("benchmark.csv", "benchmark2.csv", "benchmark3.csv", "holdout.csv"):
        benchmark(client, actor_id, filename)


if __name__ == "__main__":
    main()
