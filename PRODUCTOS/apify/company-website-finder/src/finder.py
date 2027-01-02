"""Decide el sitio oficial de una empresa y con qué confianza."""
import re
from dataclasses import asdict, dataclass, field, replace

from . import sources
from .index import Index
from .names import core, in_text, tokens
from .sources import Candidate
from .web import Api, ApiError, Page, Site, domain_of, is_foreign, registrable

# Dominio nacional por país; el resto usa el código ISO en minúsculas
TLDS = {"GB": ["co.uk"], "US": [], "MX": ["com.mx", "mx"], "BR": ["com.br"], "AU": ["com.au"], "NZ": ["co.nz"],
        "JP": ["co.jp", "jp"], "KR": ["co.kr"], "ZA": ["co.za"], "AR": ["com.ar"], "CO": ["com.co", "co"],
        "TR": ["com.tr"], "SG": ["com.sg"], "IN": ["in", "co.in"], "IL": ["co.il"]}
TRUSTED = ("brreg", "prh", "wikidata")
GLOBAL = "global-domain"   # el .com de una empresa que la fuente lista con el dominio de otro país


@dataclass
class Result:
    input: str
    found: bool = False
    website: str | None = None
    domain: str | None = None
    confidence: int = 0
    source: str | None = None
    evidence: list[str] = field(default_factory=list)
    matchedName: str | None = None
    registryId: str | None = None
    sourceUrl: str | None = None
    alternatives: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)

    def row(self) -> dict:
        return asdict(self)


def guesses(name: str, country: str | None) -> list[Candidate]:
    """Dominios que el propio nombre sugiere."""
    words = core(name)
    slugs = list(dict.fromkeys(["".join(words), "-".join(words)]))
    endings = (TLDS.get(country, [country.lower()]) if country else []) + ["com"]
    return [Candidate(f"https://{slug}.{end}/", "name-guess", name, 1.0)
            for slug in slugs if 3 <= len(slug) <= 40 and slug.isascii() for end in endings]


def main_site(name: str, country: str | None, candidate: Candidate) -> Candidate | None:
    """Sitio principal probable cuando la fuente solo da una tienda, sección o versión de otro país."""
    host = domain_of(candidate.url)
    parent, slug = registrable(host), "".join(core(name))
    if parent.split(".")[0].replace("-", "") != slug:   # el dominio no lleva el nombre: no se supone nada
        return None
    if host != parent:
        return replace(candidate, url=f"https://{parent}/")
    if is_foreign(host, country or candidate.country):
        return replace(candidate, url=f"https://{parent.split('.')[0]}.com/", source=GLOBAL)
    return None


def has_id(number: str, text: str) -> bool:
    """Busca el número de registro tolerando espacios, puntos y guiones."""
    digits = re.sub(r"\D", "", number)
    return bool(re.search(r"(?<!\d)" + r"[\s.\-]?".join(digits) + r"(?!\d)", text))


def grade(name: str, country: str | None, candidate: Candidate, page: Page) -> tuple[int, list[str]]:
    """Confianza de 0 a 98 y las razones."""
    if page.state in ("dead", "parked"):
        return 0, []
    trusted = candidate.source in TRUSTED
    if page.state == "unreachable" and not trusted:
        return 0, []
    if candidate.source == GLOBAL:   # puede ser otra empresa: exige el nombre en el título
        same = in_text(name, page.title) and not (country and candidate.country and candidate.country != country)
        return (82, ["domain-matches-name", "name-in-title"]) if same else (0, [])
    evidence = [f"listed-in-{candidate.source}"] if trusted else ["domain-matches-name"]
    in_title = in_text(name, page.title)
    in_body = in_title or in_text(name, page.text)
    if in_title:
        evidence.append("name-in-title")
    elif in_body:
        evidence.append("name-on-page")
    if candidate.registry_id and has_id(candidate.registry_id, page.text):
        return 98, evidence + ["registry-number-on-page"]
    if trusted:
        in_domain = "".join(core(name)) in domain_of(candidate.url).replace("-", "")
        if in_domain:
            evidence.append("domain-matches-name")
        if page.state == "unreachable":   # sin ver la página solo se acepta si el dominio lleva el nombre
            points = 65 if in_domain else 40
        elif in_title or in_body:
            points = 92 if in_title else 88
        elif in_domain:
            points = 80
        else:  # una página con bastante texto que no menciona a la empresa es mala señal
            points = 50 if page.state == "ok" and len(page.text) > 500 else 70
        points -= round((1 - candidate.score) * 100)
        # Homónimo de otro país: lo delata la terminación del sitio. En un .com pesa menos, porque la fuente
        # suele anotar la sede de una filial (Dyson en Singapur)
        if country and is_foreign(domain_of(candidate.url), country):
            points -= 45
        elif country and candidate.country and candidate.country != country:
            points -= 30
    else:
        # Un nombre de una sola palabra se repite mucho: el dominio y el título no bastan
        long_name = len(core(name)) >= 2 or len(tokens(name)) >= 2 and in_text_full(name, page)
        local = bool(country) and domain_of(page.url or candidate.url).endswith("." + country.lower())
        points = 0 if not in_title else 75 if long_name else 62 if local else 50
    return max(points, 0), evidence


def in_text_full(name: str, page: Page) -> bool:
    """El nombre completo, con forma legal, aparece en la página."""
    return f" {' '.join(tokens(name))} " in f" {' '.join(tokens(page.title + ' ' + page.text))} "


class Finder:
    def __init__(self, index: Index, brreg: Api, prh: Api, site: Site, min_confidence: int = 60):
        self.index, self.brreg, self.prh, self.site = index, brreg, prh, site
        self.minimum = min_confidence

    async def _candidates(self, name: str, country: str | None, flags: list[str]) -> list[Candidate]:
        last = tokens(name)[-1]
        jobs = []
        if country == "NO" or not country and last == "asa":
            jobs.append(("brreg", sources.brreg(self.brreg, name)))
        if country == "FI" or not country and last in ("oy", "oyj"):
            jobs.append(("prh", sources.prh(self.prh, name)))
        found = self.index.lookup(name, country)
        for label, job in jobs:
            try:
                found += await job
            except ApiError:
                flags.append(f"{label}-unavailable")
        # Primero el mismo país, sin baja y con el nombre más parecido
        return sorted(found, key=lambda c: (bool(country and c.country and c.country != country),
                                            bool(c.flags), -c.score))

    async def find(self, line: str, name: str, country: str | None) -> Result:
        result = Result(line)
        if not core(name):
            result.flags.append("invalid-name")
            return result
        listed = await self._candidates(name, country, result.flags)
        best, seen = None, {}
        options = []
        for candidate in listed[:4]:   # el sitio principal se prueba antes que la versión parcial
            options += [c for c in (main_site(name, country, candidate), candidate) if c]
        for group in (options, guesses(name, country)):
            for candidate in group:
                domain = domain_of(candidate.url)
                if domain in seen:
                    continue
                page = await self.site.visit(candidate.url)
                points, evidence = grade(name, country, candidate, page)
                final = domain_of(page.url) if page.state == "ok" else domain
                # Otra versión del mismo sitio, o la del país desde donde corre el programa: se deja la original
                home = country or candidate.country
                if registrable(final) == registrable(domain) or candidate.source in (*TRUSTED, GLOBAL) \
                        and is_foreign(final, home) and not is_foreign(domain, home):
                    page.url, final = candidate.url, domain
                seen[domain] = seen[final] = points
                if points and (best is None or points > best[0]):
                    best = (points, evidence, candidate, page, final)
                # Con un buen sitio principal ya no hace falta la versión parcial de la misma empresa
                if points >= 80 and candidate not in listed:
                    seen.update({domain_of(c.url): 0 for c in listed if c.source_url == candidate.source_url})
                if best and best[0] >= 95:
                    break
            if best and best[0] >= self.minimum:  # las conjeturas solo se prueban si las fuentes no bastan
                break
        if best is None:
            return result
        points, evidence, candidate, page, final = best
        # Dos empresas con el mismo nombre y sitios distintos: baja la confianza salvo prueba directa
        own = {registrable(final), registrable(domain_of(candidate.url))}
        rivals = [d for d, p in seen.items() if registrable(d) not in own and p >= points - 5]
        if rivals and points < 95:
            points -= 15
            result.flags.append("ambiguous-name")
        result.confidence = points
        result.alternatives = [d for d, p in seen.items() if p and d not in (final, domain_of(candidate.url))][:3]
        if points < self.minimum:
            result.alternatives = [final, *result.alternatives][:3]
            result.flags.append("low-confidence")
            return result
        result.found, result.domain, result.evidence = True, final, evidence
        result.website = page.url if page.state == "ok" else candidate.url
        result.source, result.matchedName = candidate.source, candidate.name
        result.registryId, result.sourceUrl = candidate.registry_id, candidate.source_url or None
        result.flags += candidate.flags + {"blocked": ["site-blocks-checks"], "unreachable": ["site-unreachable"]}.get(page.state, [])
        if country and candidate.country and candidate.country != country:
            result.flags.append("listed-in-other-country")
        return result
