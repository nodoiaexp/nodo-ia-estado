"""Peticiones HTTP: reintentos para las API y lectura cuidadosa de páginas de inicio."""
import asyncio
import html
import ipaddress
import re
import socket
import time
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx

BOT = "CompanyWebsiteFinder"
USER_AGENT = f"{BOT}/0.1 (Apify Actor; automated company website check)"
MAX_BYTES = 600_000   # tope por página: basta para título y pie
MAX_REDIRECTS = 5
PARKED = re.compile(
    r"domain (?:name )?(?:is|may be) for sale|buy this domain|this domain is parked|parked free|"
    r"sedoparking|hugedomains|domain has expired|dette domenet er til salgs", re.I)


class ApiError(Exception):
    """La fuente no respondió bien después de los reintentos."""


class Api:
    """Cliente JSON de una fuente, con ritmo máximo y respeto de Retry-After."""

    def __init__(self, client: httpx.AsyncClient, interval: float, retries: int = 2):
        self.client, self.interval, self.retries = client, interval, retries
        self.lock = asyncio.Lock()
        self.next_at = 0.0

    async def get(self, url: str, params: dict) -> dict:
        for attempt in range(self.retries + 1):
            async with self.lock:  # una petición a la vez por fuente
                await asyncio.sleep(max(0.0, self.next_at - time.monotonic()))
                try:
                    response = await self.client.get(url, params=params, timeout=20)
                    status = response.status_code
                except httpx.HTTPError:
                    response, status = None, 0
                wait = 2.0 ** attempt
                if status == 200:
                    try:
                        data = response.json()
                    except ValueError:
                        data = None
                    if isinstance(data, dict) and "error" not in data:
                        self.next_at = time.monotonic() + self.interval
                        return data
                elif status and status != 429 and status < 500:  # error nuestro: no insistir
                    self.next_at = time.monotonic() + self.interval
                    raise ApiError(f"HTTP {status}")
                if response is not None and response.headers.get("retry-after", "").isdigit():
                    wait = max(wait, int(response.headers["retry-after"]))
                if wait > 20:
                    raise ApiError("source asked for a long pause")
                self.next_at = time.monotonic() + wait
        raise ApiError("source unavailable")


@dataclass
class Page:
    """Resultado de visitar una página de inicio."""
    state: str            # ok, blocked, unreachable (existe pero no contestó), dead, parked
    url: str = ""
    title: str = ""       # título y nombre del sitio
    text: str = ""


def clean_url(raw: str) -> str | None:
    """Normaliza una dirección; None si no es un sitio web público."""
    raw = (raw or "").strip()
    if not raw:
        return None
    if "://" not in raw:
        raw = "https://" + raw
    try:
        parts = urlsplit(raw)
        port = parts.port
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not parts.hostname or "." not in parts.hostname:
        return None
    if port not in (None, 80, 443) or parts.username:
        return None
    return parts.geturl()


def domain_of(url: str) -> str:
    host = (urlsplit(url).hostname or "").lower()
    return host.removeprefix("www.")


# Segundos niveles que funcionan como terminación (co.uk, com.mx...)
SECOND_LEVEL = {"co", "com", "net", "org", "gob", "gov", "ac", "edu", "or", "ne"}
# Perfiles en plataformas: no son el sitio de la empresa
PLATFORMS = {"facebook.com", "instagram.com", "linkedin.com", "twitter.com", "x.com", "youtube.com", "tiktok.com",
             "wikipedia.org", "archive.org", "google.com", "t.me"}


def registrable(host: str) -> str:
    """Dominio que se compra: 'de.delta.com' -> 'delta.com', 'a.b.co.uk' -> 'b.co.uk'."""
    parts = host.lower().split(".")
    size = 3 if len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in SECOND_LEVEL else 2
    return ".".join(parts[-size:])


def is_foreign(host: str, country: str | None) -> bool:
    """True si el dominio es la terminación nacional de otro país. '.io', '.co' y similares se usan en todo el mundo."""
    ending = host.rsplit(".", 1)[-1]
    national = {"GB": "uk"}.get(country, (country or "").lower())
    generic = {"io", "ai", "co", "me", "tv", "eu", "app", "cc", "fm", "ly", "gg", "to", "sh"}
    return len(ending) == 2 and ending != national and (ending not in generic or host.count(".") > 1)


def site_rank(url: str, country: str | None) -> tuple:
    """Orden entre varios sitios de una misma empresa: menor es mejor."""
    host, path = domain_of(url), urlsplit(url).path.strip("/")
    ending = host.rsplit(".", 1)[-1]
    return host != registrable(host), is_foreign(host, country), ending != "com", len(host), len(path), url


async def is_public(host: str) -> bool:
    """Evita visitar direcciones internas (la lista de nombres viene de terceros)."""
    try:
        found = await asyncio.get_running_loop().getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError):
        return False
    return bool(found) and all(ipaddress.ip_address(item[4][0]).is_global for item in found)


def extract(body: str) -> tuple[str, str]:
    """Título y texto visible aproximado de un HTML."""
    title = " ".join(re.findall(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)[:1])
    for tag in re.findall(r"<meta\b[^>]*>", body, re.I):
        if re.search(r"og:site_name|application-name", tag, re.I):
            value = re.search(r"content\s*=\s*(\"[^\"]*\"|'[^']*')", tag, re.I)
            if value:
                title += " | " + value.group(1)[1:-1]
    text = re.sub(r"<(script|style|noscript)\b.*?</\1\s*>", " ", body, flags=re.I | re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(title).strip(), re.sub(r"\s+", " ", html.unescape(text)).strip()


class Site:
    """Visita páginas de inicio: una por dominio, respetando robots.txt."""

    def __init__(self, client: httpx.AsyncClient, public=is_public):
        self.client, self.public = client, public

    async def _read(self, url: str) -> tuple[int, str, str]:
        """Sigue redirecciones a mano para revisar cada destino. Devuelve estado, URL final y cuerpo."""
        for _ in range(MAX_REDIRECTS + 1):
            if not clean_url(url) or not await self.public(urlsplit(url).hostname):
                return 0, url, ""
            async with self.client.stream("GET", url, timeout=12) as response:
                if response.is_redirect:
                    url = urljoin(url, response.headers.get("location", ""))
                    continue
                body = b""
                async for chunk in response.aiter_bytes():
                    body += chunk
                    if len(body) >= MAX_BYTES:
                        break
                return response.status_code, url, body.decode(response.charset_encoding or "utf-8", "replace")
        return 0, url, ""

    async def _allowed(self, url: str) -> bool:
        status, _, body = await self._read(urljoin(url, "/robots.txt"))
        if status != 200 or "<html" in body[:500].lower():  # sin robots.txt válido: permitido
            return True
        rules = RobotFileParser()
        rules.parse(body.splitlines())
        return rules.can_fetch(BOT, url)

    async def visit(self, url: str) -> Page:
        try:
            if not await self._allowed(url):
                return Page("blocked", url)
            status, final, body = await self._read(url)
        except httpx.HTTPError:   # corte o espera agotada; si el dominio ya no existe, está muerto
            return Page("unreachable" if await self.public(urlsplit(url).hostname) else "dead", url)
        except (httpx.InvalidURL, LookupError, ValueError):
            return Page("dead", url)
        if status in (401, 403, 405, 406, 429, 503):
            return Page("blocked", url)
        if status >= 500:
            return Page("unreachable", url)
        if status != 200:
            return Page("dead", url)
        title, text = extract(body)
        if PARKED.search(title + " " + text[:3000]):
            return Page("parked", final)
        return Page("ok", final, title, text)
