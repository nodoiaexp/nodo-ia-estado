"""Registros oficiales con sitio web: Brreg (NLOD 2.0) y PRH (CC BY 4.0). Wikidata va en index.py."""
from dataclasses import dataclass, field

from .names import similarity
from .web import Api, clean_url

BRREG = "https://data.brreg.no/enhetsregisteret/api/enheter"
PRH = "https://avoindata.prh.fi/opendata-ytj-api/v3/companies"
MIN_NAME = 0.88   # parecido mínimo entre el nombre pedido y el de la fuente


@dataclass
class Candidate:
    url: str
    source: str
    name: str
    score: float                       # parecido del nombre, 0 a 1
    source_url: str = ""
    registry_id: str | None = None
    country: str | None = None
    flags: list[str] = field(default_factory=list)


async def brreg(api: Api, name: str) -> list[Candidate]:
    data = await api.get(BRREG, {"navn": name, "size": 10})
    result = []
    for unit in data.get("_embedded", {}).get("enheter", []):
        # ENK = empresa de una sola persona: se omite para no tratar datos personales
        if unit.get("organisasjonsform", {}).get("kode") == "ENK":
            continue
        url, score = clean_url(unit.get("hjemmeside", "")), similarity(name, unit.get("navn", ""))
        if not url or score < MIN_NAME:
            continue
        number = unit["organisasjonsnummer"]
        flags = [flag for key, flag in (("konkurs", "bankrupt"), ("underAvvikling", "winding-up")) if unit.get(key)]
        result.append(Candidate(url, "brreg", unit["navn"], score, f"{BRREG}/{number}", number, "NO", flags))
    return result


async def prh(api: Api, name: str) -> list[Candidate]:
    data = await api.get(PRH, {"name": name})
    result = []
    for company in data.get("companies", []):
        names = [n["name"] for n in company.get("names", []) if n.get("name") and not n.get("endDate")]
        url = clean_url((company.get("website") or {}).get("url", ""))
        if not names or not url or company.get("endDate"):
            continue
        best = max(names, key=lambda n: similarity(name, n))
        score, number = similarity(name, best), company["businessId"]["value"]
        if score >= MIN_NAME:
            result.append(Candidate(url, "prh", best, score, f"{PRH}?businessId={number}", number, "FI"))
    return result
