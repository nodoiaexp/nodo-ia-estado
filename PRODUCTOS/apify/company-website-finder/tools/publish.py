"""Pone precio y publica el Actor. Solo después de revisar la prueba (mínimo 95 % de aciertos).

Uso: APIFY_TOKEN en el entorno; python -m tools.publish --yes
"""
import json
import os
import sys
from datetime import UTC, datetime

from apify_client import ApifyClient

from tools.deploy import ROOT

PRICE_USD = 0.001


def main() -> None:
    if sys.argv[1:] != ["--yes"]:
        sys.exit("Publicar es visible para todos: agrega --yes.")
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    config = json.loads((ROOT / ".actor" / "actor.json").read_text())
    name = f"{client.user().get().username}/{config['name']}"
    actor = client.actor(name)
    now = datetime.now(UTC).isoformat()
    pricing = {
        "pricingModel": "PAY_PER_EVENT", "apifyMarginPercentage": 0.2, "createdAt": now, "startedAt": now,
        "pricingPerEvent": {"actorChargeEvents": {"website-found": {
            "eventTitle": "Website found",
            "eventDescription": "One company website that passed your minimum confidence. Companies not found are free.",
            "eventPriceUsd": PRICE_USD, "isPrimaryEvent": True}}}}
    # Primero el precio: así nunca queda pública sin cobrar
    actor.update(pricing_infos=[pricing])
    saved = actor.get().pricing_infos or []
    if not saved or saved[-1].pricing_model != "PAY_PER_EVENT":
        sys.exit("El precio no quedó guardado; no se publica.")
    actor.update(is_public=True, title=config["title"], description=config["description"],
                 categories=["LEAD_GENERATION"])
    print("Pública:", actor.get().is_public, f"| https://apify.com/{name}")


if __name__ == "__main__":
    main()
