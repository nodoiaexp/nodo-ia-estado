"""Fuentes abiertas de sitios web: Wikidata (CC0), Brreg (NLOD 2.0) y PRH (CC BY 4.0)."""
from dataclasses import dataclass, field

from .names import core, similarity
from .web import Api, clean_url

WIKIDATA = "https://www.wikidata.org/w/api.php"
BRREG = "https://data.brreg.no/enhetsregisteret/api/enheter"
PRH = "https://avoindata.prh.fi/opendata-ytj-api/v3/companies"
MIN_NAME = 0.88   # parecido mínimo entre el nombre pedido y el de la fuente

# Propiedades que solo suelen tener las organizaciones: sector, sede, forma legal, director, empleados, bolsa,
# filial, matriz, OpenCorporates
ORG_PROPS = {"P452", "P159", "P1454", "P169", "P1128", "P414", "P355", "P749", "P1320"}
# País de Wikidata -> código ISO, para detectar homónimos de otro país
COUNTRIES = {
    "Q30": "US", "Q145": "GB", "Q183": "DE", "Q142": "FR", "Q38": "IT", "Q29": "ES", "Q45": "PT", "Q55": "NL",
    "Q31": "BE", "Q39": "CH", "Q40": "AT", "Q20": "NO", "Q33": "FI", "Q34": "SE", "Q35": "DK", "Q27": "IE",
    "Q36": "PL", "Q213": "CZ", "Q28": "HU", "Q218": "RO", "Q41": "GR", "Q16": "CA", "Q96": "MX", "Q155": "BR",
    "Q414": "AR", "Q298": "CL", "Q739": "CO", "Q408": "AU", "Q664": "NZ", "Q17": "JP", "Q148": "CN",
    "Q884": "KR", "Q668": "IN", "Q334": "SG", "Q43": "TR", "Q258": "ZA", "Q801": "IL",
}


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


def _values(entity: dict, prop: str) -> list:
    """Valores vigentes de una propiedad; si hay preferidos, solo esos."""
    claims = [c for c in entity.get("claims", {}).get(prop, [])
              if c.get("rank") != "deprecated" and "P582" not in c.get("qualifiers", {})  # P582 = fecha final
              and c.get("mainsnak", {}).get("snaktype") == "value"]
    best = [c for c in claims if c.get("rank") == "preferred"] or claims
    return [c["mainsnak"]["datavalue"]["value"] for c in best]


async def wikidata(api: Api, name: str, country: str | None) -> list[Candidate]:
    query = " ".join(core(name))
    found = await api.get(WIKIDATA, {
        "action": "query", "list": "search", "srsearch": f"{query} haswbstatement:P856", "srlimit": 8,
        "format": "json", "formatversion": 2, "maxlag": 5})
    ids = [hit["title"] for hit in found.get("query", {}).get("search", [])]
    if not ids:
        return []
    data = await api.get(WIKIDATA, {
        "action": "wbgetentities", "ids": "|".join(ids), "props": "labels|aliases|claims",
        "format": "json", "formatversion": 2, "maxlag": 5})
    result = []
    for qid, entity in data.get("entities", {}).items():
        if not ORG_PROPS & set(entity.get("claims", {})):
            continue
        names = {v["value"] for v in entity.get("labels", {}).values()}
        names |= {a["value"] for group in entity.get("aliases", {}).values() for a in group}
        if not names:
            continue
        best = max(sorted(names), key=lambda n: similarity(name, n))
        score = similarity(name, best)
        url = next((u for u in map(clean_url, _values(entity, "P856")) if u), None)
        if score < MIN_NAME or not url:
            continue
        codes = [COUNTRIES.get(v.get("id")) for v in _values(entity, "P17")]
        where = country if country in codes else next((c for c in codes if c), None)
        flags = ["dissolved"] if _values(entity, "P576") else []
        result.append(Candidate(url, "wikidata", best, score, f"https://www.wikidata.org/wiki/{qid}",
                                country=where, flags=flags))
    return result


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
