"""Pruebas sin red: las fuentes y los sitios se simulan."""
import asyncio
import json
import unittest
from urllib.parse import parse_qs

import httpx

from src.finder import Finder, has_id
from src.main import process, unique
from src.names import core, in_text, parse_line, similarity
from src.web import Api, Site, clean_url, extract


def entity(label, url, country="Q30", **claims):
    def claim(value):
        return [{"rank": "normal", "mainsnak": {"snaktype": "value", "datavalue": {"value": value}}}]
    return {"labels": {"en": {"value": label}}, "aliases": {},
            "claims": {"P856": claim(url), "P17": claim({"id": country}), "P452": claim({"id": "Q1"}),
                       **{k: claim(v) for k, v in claims.items()}}}


class Fake:
    """Internet de mentira."""

    def __init__(self, sites=None, entities=None, units=None, companies=None, wikidata_status=200):
        self.sites, self.entities = sites or {}, entities or {}
        self.units, self.companies = units or [], companies or []
        self.wikidata_status, self.calls = wikidata_status, []

    def __call__(self, request):
        host, query = request.url.host, parse_qs(request.url.query.decode())
        self.calls.append(str(request.url))
        if host == "www.wikidata.org":
            if self.wikidata_status != 200:
                return httpx.Response(self.wikidata_status)
            if query["action"] == ["query"]:
                return httpx.Response(200, json={"query": {"search": [{"title": q} for q in self.entities]}})
            return httpx.Response(200, json={"entities": self.entities})
        if host == "data.brreg.no":
            return httpx.Response(200, json={"_embedded": {"enheter": self.units}})
        if host == "avoindata.prh.fi":
            return httpx.Response(200, json={"companies": self.companies})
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
            return await Finder(api, api, api, Site(client, public), minimum).find(name, name, country)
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
        fake = Fake({"www.siemens.com": page("Siemens - Home")}, {"Q1": entity("Siemens", "https://www.siemens.com/", "Q183")})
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
        fake = Fake({"www.delta.com": page("Delta")}, {"Q1": entity("Delta", "https://www.delta.com")})
        r = find(fake, "Delta", "MX", 65)
        self.assertFalse(r.found)
        self.assertEqual(r.alternatives[0], "delta.com")

    def test_namesakes_lower_confidence(self):
        fake = Fake({"a.com": page("Apex"), "b.com": page("Apex")},
                    {"Q1": entity("Apex", "https://a.com"), "Q2": entity("Apex", "https://b.com")})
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

    def test_robots_is_respected(self):
        site = {**page("Siemens"), "robots": "User-agent: *\nDisallow: /"}
        fake = Fake({"www.siemens.com": site}, {"Q1": entity("Siemens", "https://www.siemens.com/")})
        r = find(fake, "Siemens")
        self.assertEqual(r.confidence, 72)
        self.assertIn("site-blocks-checks", r.flags)
        self.assertNotIn("https://www.siemens.com/", fake.calls)

    def test_redirect_to_internal_host_is_refused(self):
        site = {"status": 302, "headers": {"location": "https://internal.example.com/"}}
        fake = Fake({"www.siemens.com": site, "internal.example.com": page("Siemens")},
                    {"Q1": entity("Siemens", "https://www.siemens.com/")})
        self.assertFalse(find(fake, "Siemens").found)
        self.assertFalse([c for c in fake.calls if "internal.example.com" in c])

    def test_source_down_is_flagged(self):
        r = find(Fake(wikidata_status=503), "Blue River")
        self.assertFalse(r.found)
        self.assertIn("wikidata-unavailable", r.flags)

    def test_invalid_name(self):
        self.assertEqual(find(Fake(), "***").flags, ["invalid-name"])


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
