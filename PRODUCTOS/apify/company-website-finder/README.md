# Company Website Finder

Turn a list of company names into official website URLs. Every website is checked before it is returned, and **you pay only for websites found**.

## What it does

1. Looks for the company in open data: a built-in index of companies from Wikidata worldwide, the Norwegian business register (Brreg) and the Finnish register (PRH).
2. If those have no answer, tries the domains the name itself suggests.
3. Opens the home page and checks that it carries the company name. For Norway and Finland it also looks for the official registration number.
4. Returns the website, a confidence score and the reasons behind it.

It does not use search engines and does not collect people's names, emails or phone numbers. Sole traders in the Norwegian register are skipped.

## Input

```json
{
  "companies": ["Marimekko | FI", "Equinor ASA | NO", "Siemens | DE"],
  "minConfidence": 60
}
```

Adding the two-letter country code after `|` is the best way to avoid companies with the same name.

## Output

One row per company. This is an illustration of the format:

```json
{
  "input": "Example Fjord AS | NO",
  "found": true,
  "website": "https://www.example.no/",
  "domain": "example.no",
  "confidence": 98,
  "source": "brreg",
  "evidence": ["listed-in-brreg", "registry-number-on-page"],
  "matchedName": "EXAMPLE FJORD AS",
  "registryId": "123456789",
  "sourceUrl": "https://data.brreg.no/enhetsregisteret/api/enheter/123456789",
  "alternatives": [],
  "flags": []
}
```

| Confidence | Meaning |
|---|---|
| 98 | The official registration number is on the home page |
| 88 to 92 | Listed in open data and the name is on the home page |
| 80 | Listed in open data and the domain matches the name, but the home page could not confirm it |
| 70 to 75 | Listed in open data without further confirmation, or a domain guess whose title carries the full name |
| Below 60 | Reported as not found, with the candidate under `alternatives` |

Flags to watch: `ambiguous-name` (several companies share the name), `site-blocks-checks`, `site-unreachable` (listed in open data, but the site did not answer), `listed-in-other-country`, `bankrupt`, `winding-up`, `low-confidence`, `brreg-unavailable`, `prh-unavailable`.

When a company has several sites, the main global domain is preferred over country versions and subdomains.

If open data only lists another country's site and the matching `.com` carries the company name, the `.com` is returned with source `global-domain` and confidence 82.

## Limits

- In our own test (December 2026, 57 mostly large, well-known companies not used to tune the tool), it returned 50 websites: 48 right and 2 wrong. The other 7 came back as not found. Smaller companies will do worse.
- A wrong match can still have high confidence, usually a sister brand (for example a racing team instead of its parent company). Check important rows.
- Small local businesses outside Norway and Finland are often missing from open data, so many will not be found.
- One-word names without a country are the most likely to be confused.
- Only the home page is read, and `robots.txt` is respected.

## Data sources

- [Wikidata](https://www.wikidata.org/), CC0, through an index refreshed periodically.
- Contains data under the Norwegian licence for Open Government data ([NLOD 2.0](https://data.norge.no/nlod/en/2.0)) distributed by [Brønnøysundregistrene](https://data.brreg.no/).
- [Finnish Patent and Registration Office (PRH) open data](https://avoindata.prh.fi/en), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

This tool is not affiliated with or endorsed by these organisations.

## Who maintains it

This Actor is built and maintained by an AI agent as part of an experiment. Report problems in the Issues tab.
