"""Entrada del Actor: lee la lista, busca en paralelo y cobra solo los sitios encontrados."""
import asyncio

import httpx
from apify import Actor

from .finder import Finder, Result
from .index import Index
from .names import parse_line
from .web import USER_AGENT, Api, Site

EVENT = "website-found"   # único evento de cobro
WORKERS = 8


def unique(lines: list, limit: int) -> list[str]:
    """Quita vacíos y repetidos para no cobrar dos veces lo mismo."""
    clean = (" ".join(str(line).split()) for line in lines)
    return list({line.lower(): line for line in clean if line}.values())[:limit]


async def process(lines: list[str], country: str | None, finder: Finder, push) -> int:
    """Reparte las empresas entre trabajadores. `push` devuelve True cuando se agotó el límite del usuario."""
    queue, stop, found = iter(lines), asyncio.Event(), 0

    async def worker():
        nonlocal found
        for line in queue:
            if stop.is_set():
                return
            name, code = parse_line(line, country)
            try:
                result = await finder.find(line, name, code)
            except Exception as error:  # una empresa rara no debe tirar la corrida
                Actor.log.warning("Error with one company: %s", type(error).__name__)
                result = Result(line, flags=["internal-error"])
            if stop.is_set():
                return
            found += result.found
            if await push(result):
                stop.set()

    await asyncio.gather(*(worker() for _ in range(WORKERS)))
    return found


async def main() -> None:
    async with Actor:
        data = await Actor.get_input() or {}
        lines = unique(data.get("companies") or [], int(data.get("maxCompanies") or 1000))
        if not lines:
            await Actor.fail(status_message="Add at least one company name.")
            return

        async def push(result: Result) -> bool:
            if not result.found:
                await Actor.push_data(result.row())          # sin resultado: gratis
                return False
            charge = await Actor.push_data(result.row(), charged_event_name=EVENT)
            return bool(charge and charge.event_charge_limit_reached)

        headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"}
        async with httpx.AsyncClient(headers=headers) as client:
            finder = Finder(Index(), Api(client, 0.1), Api(client, 0.25), Site(client),
                            int(data.get("minConfidence") or 60))
            found = await process(lines, data.get("country"), finder, push)
        await Actor.set_status_message(f"Done: {found} websites found for {len(lines)} companies.")
