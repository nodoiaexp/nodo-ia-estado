"""Pruebas sin red: las fuentes y los sitios se simulan."""
import asyncio
import json
import sqlite3
import time
import unittest
from urllib.parse import unquote_plus

import httpx

from src.finder import Finder, has_id
from src.index import SCHEMA, Index, key
from src.main import process, unique
from src.names import core, in_text, parse_line, similarity
from src.web import Api, Site, clean_url, extract, registrable
from tools import build_index


def index(rows):
    """Índice temporal en memoria: (id, nombre, país, sitio)."""
    built = Index.__new__(Index)
    built.db = sqlite3.connect(":memory:")
    built.db.executescript(SCHEMA)
    for qid, name, country, url in rows:
        built.db.execute("INSERT OR IGNORE INTO company VALUES (?, ?, ?)", (qid, country, url))
        built.db.execute("INSERT OR IGNORE INTO name VALUES (?, ?, ?)", (key(name), qid, name))
    return built


class Fake:
    """Internet de mentira."""

    def __init__(self, sites=None, known=(), units=None, companies=None, prh_status=200):
        self.sites, self.index = sites or {}, index(known)
        self.units, self.companies = units or [], companies or []
        self.prh_status, self.calls = prh_status, []

    def __call__(self, request):
        host = request.url.host
        self.calls.append(str(request.url))
        if host == "data.brreg.no":
            return httpx.Response(200, json={"_embedded": {"enheter": self.units}})
        if host == "avoindata.prh.fi":
            return httpx.Response(self.prh_status, json={"companies": self.companies})
        answer = self.sites.get(host)
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text=answer["robots"]) if answer and "robots" in answer else httpx.Response(404)
        if not answer:
            raise httpx.ConnectError("no existe")
        return httpx.Response(answer.get("status", 200), headers=answer.get("headers", {}), text=answer.get("html", ""))


async def public(host):
    return host != "internal.example.com"


def find(fake, name, country=None, minimum=60):
    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(fake)) as client:
            api = Api(client, 0, retries=0)
            return await Finder(fake.index, api, api, Site(client, public), minimum).find(name, name, country)
    return asyncio.run(go())


def page(title, body=""):
    return {"html": f"<html><head><title>{title}</title></head><body>{body}</body></html>"}


class Names(unittest.TestCase):
    def test_core(self):
        self.assertEqual(core("Müller & Söhne GmbH"), ["muller", "and", "sohne"])
        self.assertEqual(core("Tiffany & Co."), ["tiffany"])
        self.assertEqual(core("Grupo Uno S.A. de C.V.")[:2], ["grupo", "uno"])
        self.assertEqual(core("AS"), ["as"])
        self.assertEqual(core("***"), [])

    def test_similarity(self):
        self.assertEqual(similarity("Equinor ASA", "EQUINOR"), 1.0)
        self.assertEqual(similarity("Face Book", "Facebook Inc"), 1.0)
        self.assertLess(similarity("Delta Air Lines", "Delta Faucet"), 0.88)

    def test_in_text_needs_whole_words(self):
        self.assertTrue(in_text("Visa Inc", "Visa | Pay everywhere"))
        self.assertFalse(in_text("Visa Inc", "Visalia hotels"))

    def test_parse_line(self):
        self.assertEqual(parse_line("Marimekko | fi", None), ("Marimekko", "FI"))
        self.assertEqual(parse_line("A|B Studio", "us"), ("A|B Studio", "US"))
        self.assertEqual(parse_line("Acme", ""), ("Acme", None))


class Web(unittest.TestCase):
    def test_clean_url(self):
        self.assertEqual(clean_url("www.equinor.com"), "https://www.equinor.com")
        for bad in ("", "ftp://a.com", "https://localhost", "https://a.com:8080", "http://u:p@a.com", "http://[x"):
            self.assertIsNone(clean_url(bad), bad)

    def test_registrable(self):
        for host, expected in (("de.delta.com", "delta.com"), ("shop.a.co.uk", "a.co.uk"), ("ab.no", "ab.no")):
            self.assertEqual(registrable(host), expected)

    def test_extract(self):
        title, text = extract("<title>A &amp; B</title><meta property='og:site_name' content=\"L'Oreal\">"
                              "<script>secret</script><p>Hi</p>")
        self.assertIn("A & B", title)
        self.assertIn("L'Oreal", title)
        self.assertNotIn("secret", text)

    def test_registry_number(self):
        self.assertTrue(has_id("923609016", "Org.nr. 923 609 016 MVA"))
        self.assertTrue(has_id("0111316-2", "Y-tunnus 0111316-2"))
        self.assertFalse(has_id("923609016", "tel 1923609016"))


class Find(unittest.TestCase):
    def test_wikidata_verified(self):
        fake = Fake({"www.siemens.com": page("Siemens - Home")}, [("Q1", "Siemens", "DE", "https://www.siemens.com/")])
        r = find(fake, "Siemens AG", "DE")
        self.assertTrue(r.found)
        self.assertEqual((r.domain, r.source, r.confidence), ("siemens.com", "wikidata", 92))

    def test_registry_number_is_best_proof(self):
        units = [{"navn": "FJORD AS", "organisasjonsnummer": "923609016", "hjemmeside": "www.fjord.no",
                  "organisasjonsform": {"kode": "AS"}}]
        r = find(Fake({"www.fjord.no": page("Welcome", "Org.nr 923 609 016")}, units=units), "Fjord", "NO")
        self.assertEqual((r.confidence, r.registryId), (98, "923609016"))

    def test_sole_trader_is_skipped(self):
        units = [{"navn": "OLA NORDMANN", "organisasjonsnummer": "1", "hjemmeside": "ola.no",
                  "organisasjonsform": {"kode": "ENK"}}]
        self.assertFalse(find(Fake({"ola.no": page("Other")}, units=units), "Ola Nordmann", "NO").found)

    def test_finnish_closed_company_is_skipped(self):
        def company(**extra):
            return {"businessId": {"value": "0111316-2"}, "names": [{"name": "Sauna Oy"}],
                    "website": {"url": "www.sauna.fi"}, **extra}
        sites = {"www.sauna.fi": page("Sauna")}
        self.assertTrue(find(Fake(sites, companies=[company()]), "Sauna Oy").found)
        self.assertFalse(find(Fake(sites, companies=[company(endDate="2011-01-01")]), "Sauna Oy").found)

    def test_wrong_country_is_not_returned(self):
        fake = Fake({"www.delta.com": page("Delta")}, [("Q1", "Delta", "US", "https://www.delta.com")])
        r = find(fake, "Delta", "MX", 65)
        self.assertFalse(r.found)
        self.assertEqual(r.alternatives[0], "delta.com")

    def test_namesakes_lower_confidence(self):
        fake = Fake({"a.com": page("Apex"), "b.com": page("Apex")},
                    [("Q1", "Apex", "US", "https://a.com"), ("Q2", "Apex", "US", "https://b.com")])
        r = find(fake, "Apex")
        self.assertIn("ambiguous-name", r.flags)
        self.assertEqual(r.confidence, 77)
        self.assertEqual(r.alternatives, ["b.com"])

    def test_guess_needs_name_in_title(self):
        self.assertTrue(find(Fake({"bluebottlecoffee.com": page("Blue Bottle Coffee")}), "Blue Bottle Coffee").found)
        self.assertFalse(find(Fake({"bluebottlecoffee.com": page("Welcome")}), "Blue Bottle Coffee").found)
        self.assertFalse(find(Fake({"apex.com": page("Apex")}), "Apex").found)  # una palabra: no basta

    def test_parked_domain(self):
        fake = Fake({"blueriver.com": page("Blue River", "This domain is for sale. Buy this domain")})
        self.assertFalse(find(fake, "Blue River").found)

    def test_main_site_is_preferred(self):
        urls = ["https://de.delta.com/", "https://delta.jp/", "https://www.delta.com/", "https://www.delta.com/mx"]
        fake = Fake({"www.delta.com": page("Delta")}, [("Q1", "Delta", "US", u) for u in urls])
        r = find(fake, "Delta", "US")
        self.assertEqual((r.website, r.confidence, r.flags), ("https://www.delta.com/", 92, []))

    def test_partial_site_leads_to_main_site(self):
        sites = {"shop.lulu.com": page("Lulu"), "lulu.com": page("Lulu")}
        r = find(Fake(sites, [("Q1", "Lulu", "CA", "https://shop.lulu.com/")]), "Lulu", "CA")
        self.assertEqual((r.domain, r.confidence, r.flags), ("lulu.com", 92, []))
        sites = {"rappi.com.mx": page("Rappi"), "rappi.com": page("Rappi")}
        known = [("Q1", "Rappi", "CO", "https://rappi.com.mx/")]
        self.assertEqual(find(Fake(sites, known), "Rappi", "CO").domain, "rappi.com")
        sites["rappi.com"] = page("Another business")
        self.assertNotEqual(find(Fake(sites, known), "Rappi", "CO").domain, "rappi.com")

    def test_foreign_ending_reveals_namesake(self):
        for country in ("JP", ""):   # con país en la fuente, y sin él
            fake = Fake({"clip-cor.co.jp": page("Clip")}, [("Q1", "Clip", country, "https://clip-cor.co.jp/")])
            self.assertFalse(find(fake, "Clip", "MX").found)
            self.assertTrue(find(fake, "Clip", "JP").found)

    def test_redirect_to_visitor_country_keeps_listed_site(self):
        sites = {"flixbus.com": {"status": 302, "headers": {"location": "https://flix.com.mx/"}},
                 "flix.com.mx": page("FlixBus")}
        for country in ("DE", None):
            r = find(Fake(sites, [("Q1", "FlixBus", "DE", "https://flixbus.com/")]), "FlixBus", country)
            self.assertEqual((r.domain, r.website), ("flixbus.com", "https://flixbus.com/"))

    def test_unreachable_site(self):
        sites = {"kesko.fi": {"status": 502}}
        r = find(Fake(sites, [("Q1", "Kesko", "FI", "https://kesko.fi/")]), "Kesko", "FI")
        self.assertEqual((r.domain, r.confidence, r.flags), ("kesko.fi", 65, ["site-unreachable"]))
        self.assertFalse(find(Fake(sites, [("Q1", "Other", "FI", "https://kesko.fi/")]), "Other", "FI").found)

    def test_subsidiary_country_on_global_domain(self):
        r = find(Fake({"dyson.com": page("Dyson")}, [("Q1", "Dyson", "SG", "https://dyson.com/")]), "Dyson", "GB")
        self.assertEqual((r.domain, r.confidence, r.flags), ("dyson.com", 62, ["listed-in-other-country"]))

    def test_redirect_inside_same_domain_keeps_main_site(self):
        sites = {"www.pizza.no": {"status": 302, "headers": {"location": "https://order.pizza.no/"}},
                 "order.pizza.no": page("Pizza")}
        self.assertEqual(find(Fake(sites, [("Q1", "Pizza", "NO", "https://www.pizza.no/")]), "Pizza").domain, "pizza.no")

    def test_unrelated_page_does_not_compete(self):
        sites = {"www.lego.com": {"status": 403}, "other.fr": page("Army", "text " * 200)}
        r = find(Fake(sites, [("Q1", "Lego", "FR", "https://other.fr/"), ("Q2", "Lego", "DK", "https://www.lego.com/")]), "Lego")
        self.assertEqual((r.domain, r.confidence), ("lego.com", 80))
        self.assertNotIn("ambiguous-name", r.flags)

    def test_robots_is_respected(self):
        site = {**page("Siemens"), "robots": "User-agent: *\nDisallow: /"}
        fake = Fake({"www.siemens.com": site}, [("Q1", "Siemens", "DE", "https://www.siemens.com/")])
        r = find(fake, "Siemens")
        self.assertEqual(r.confidence, 80)
        self.assertIn("site-blocks-checks", r.flags)
        self.assertNotIn("https://www.siemens.com/", fake.calls)

    def test_redirect_to_internal_host_is_refused(self):
        site = {"status": 302, "headers": {"location": "https://internal.example.com/"}}
        fake = Fake({"www.siemens.com": site, "internal.example.com": page("Siemens")},
                    [("Q1", "Siemens", "DE", "https://www.siemens.com/")])
        self.assertFalse(find(fake, "Siemens").found)
        self.assertFalse([c for c in fake.calls if "internal.example.com" in c])

    def test_source_down_is_flagged(self):
        r = find(Fake(prh_status=503), "Blue River Oy")
        self.assertFalse(r.found)
        self.assertIn("prh-unavailable", r.flags)

    def test_invalid_name(self):
        self.assertEqual(find(Fake(), "***").flags, ["invalid-name"])


class Build(unittest.TestCase):
    def run_build(self, answer, seconds=100):
        db, waits = sqlite3.connect(":memory:"), []
        client = httpx.Client(transport=httpx.MockTransport(answer))
        done = build_index.build(db, client, time.monotonic() + seconds, waits.append)
        return db, done, waits

    def test_builds_and_waits_when_told(self):
        calls = []

        def answer(request):
            calls.append(unquote_plus(request.content.decode()))
            if len(calls) == 1:
                return httpx.Response(429, headers={"retry-after": "39"})
            wd, query = "http://www.wikidata.org/entity/", calls[-1]
            text = (f"c,n\n{wd}Q1,Orkla ASA\n" if "VALUES" in query else f"k,iso\n{wd}Q20,NO\n" if "P297" in query
                    else "n\n1\n" if "COUNT" in query else f"c,k,url\n{wd}Q1,{wd}Q20,https://www.orkla.no/\n")
            return httpx.Response(200, text=text)
        db, done, waits = self.run_build(answer)
        self.assertTrue(done)
        self.assertEqual(waits[0], 39)
        built = Index.__new__(Index)
        built.db = db
        self.assertEqual(built.lookup("Orkla", "NO")[0].url, "https://www.orkla.no/")

    def test_gives_up_before_deadline_and_keeps_nothing_partial(self):
        cut = httpx.Response(200, text="c,url\nx\njava.util.concurrent.TimeoutException")
        db, done, _ = self.run_build(lambda request: cut, seconds=3)
        self.assertFalse(done)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM done").fetchone()[0], 0)


class Run(unittest.TestCase):
    def test_unique(self):
        self.assertEqual(unique(["Acme ", "", "acme", "Beta"], 10), ["acme", "Beta"])

    def test_stops_at_charge_limit(self):
        pushed = []

        class Stub:
            async def find(self, line, name, country):
                from src.finder import Result
                return Result(line, found=True)

        async def push(result):
            pushed.append(result)
            return len(pushed) >= 3
        asyncio.run(process([str(i) for i in range(50)], None, Stub(), push))
        self.assertEqual(len(pushed), 3)

    def test_schemas_are_valid_json_and_match_output(self):
        from src.finder import Result
        with open(".actor/dataset_schema.json") as f:
            fields = json.load(f)["fields"]["properties"]
        self.assertEqual(set(fields), set(Result("x").row()))
        for name in ("actor", "input_schema"):
            with open(f".actor/{name}.json") as f:
                json.load(f)


if __name__ == "__main__":
    unittest.main()
