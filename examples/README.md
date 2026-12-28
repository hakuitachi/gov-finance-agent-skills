# Live examples

Small, curated samples that show the kind of records each Actor behind these skills returns.
They are refreshed by [scripts/refresh_examples.py](../scripts/refresh_examples.py), which reads the same
**official, keyless public APIs** the Actors use, keeps only an allow-list of fields, and costs nothing to run.
The samples are illustrative: the Actors add monitoring, change detection, deduplication and stricter
privacy filtering on top of these raw public records.

| File | Actor | Official public source | Items | Refreshed (UTC) |
| --- | --- | --- | --- | --- |
| [eu-ted-tenders.json](eu-ted-tenders.json) | [eu-ted-tender-change-monitor](https://apify.com/hakuitachi/eu-ted-tender-change-monitor) | [EU TED Search API v3](https://docs.ted.europa.eu/api/index.html) | 5 | 2026-12-28T03:31:56Z |
| [uk-tenders.json](uk-tenders.json) | [uk-tenders-change-monitor](https://apify.com/hakuitachi/uk-tenders-change-monitor) | [UK Find a Tender OCDS API](https://www.find-tender.service.gov.uk/apidocumentation) | 5 | 2026-12-28T03:31:56Z |
| [sec-form-d.json](sec-form-d.json) | [sec-form-d-funding-monitor](https://apify.com/hakuitachi/sec-form-d-funding-monitor) | [SEC EDGAR latest Form D filings and primary_doc.xml](https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=D) | 5 | 2026-12-28T03:31:56Z |
| [france-company-events.json](france-company-events.json) | [france-company-events-monitor](https://apify.com/hakuitachi/france-company-events-monitor) | [BODACC open data, OpenDataSoft API v2.1](https://bodacc-datadila.opendatasoft.com/explore/dataset/annonces-commerciales/) | 5 | 2026-12-28T03:31:56Z |
| [academic-literature.json](academic-literature.json) | [academic-literature-mcp](https://apify.com/hakuitachi/academic-literature-mcp) | [OpenAlex Works API (keyless)](https://docs.openalex.org/) | 5 | 2026-12-28T03:31:56Z |

## What each sample shows

- **eu-ted-tenders.json**: Recent EU contract notices (notice type cn-standard) from distinct buyers, using the English title when TED provides one. Skill: [skills/eu-ted-tender-monitor/SKILL.md](../skills/eu-ted-tender-monitor/SKILL.md).
- **uk-tenders.json**: The latest Find a Tender releases, with tender or award stage, value, deadline or award date, and winning supplier organisations. Skill: [skills/uk-tenders-monitor/SKILL.md](../skills/uk-tenders-monitor/SKILL.md).
- **sec-form-d.json**: Recent Form D and Form D/A filings at issuer (company) level. Related-person names, addresses and phone numbers in the filing are never copied. Skill: [skills/sec-form-d-funding/SKILL.md](../skills/sec-form-d-funding/SKILL.md).
- **france-company-events.json**: Recent BODACC announcements about legal entities only. Natural persons, sole traders, companies that restricted diffusion, street addresses and judgment free text are dropped. Skill: [skills/france-company-events/SKILL.md](../skills/france-company-events/SKILL.md).
- **academic-literature.json**: Recent, most-cited works matching "bearing fault diagnosis" published in the last 120 days. Author names are omitted. Skill: [skills/academic-literature-search/SKILL.md](../skills/academic-literature-search/SKILL.md).

## Literature-review seed search

[literature-review-search.md](literature-review-search.md) is a worked example that starts from one review
question (how retrieval-augmented generation systems are evaluated), queries PubMed, arXiv and Crossref,
deduplicates by DOI and title, screens titles, and turns the result into a reading list ready to copy into a
literature review matrix. It links the spreadsheet used for that step. Rebuild the merged records with
[literature-review-search/build_seed_list.py](literature-review-search/build_seed_list.py) (standard library, no keys, no paid runs).

## Literature review matrix

[literature-review-matrix.md](literature-review-matrix.md) continues the seed search. It turns the 22 screened
papers into matrix rows in [literature-review-matrix/literature-review-matrix.csv](literature-review-matrix/literature-review-matrix.csv),
with provisional themes from the titles and the extraction columns left blank.

## EU software tender shortlist

[eu-software-tender-shortlist.md](eu-software-tender-shortlist.md) is a worked example for bid teams: one week of
EU contract notices matching CPV 722*, cleaned to notices whose CPV codes are all IT or software, with passed
deadlines dropped and the rest sorted by submission deadline. Rebuild it with
[eu-software-tender-shortlist/ted_shortlist.py](eu-software-tender-shortlist/ted_shortlist.py) (standard library, no keys, no paid runs).

## Refresh the samples

```bash
python3 scripts/refresh_examples.py          # fetch fresh samples and rewrite this folder
python3 scripts/refresh_examples.py --check  # validate the committed files only (no network)
```

Python 3.9+ standard library only; no API keys, no Apify token and no paid runs are needed.

## Get fresh data through an agent

Connect the Apify MCP Server as described in the [root README](../README.md#mcp-configuration), then ask your agent, for example:

```text
Use the eu-ted-tender-monitor skill to list EU contract notices published in the last 3 days for CPV 72200000.
```

Actor runs are pay-per-event and billed to the Apify account that authenticates the MCP connection.

## Privacy

Samples contain organisation-level public records only: no contact persons, emails, phone numbers, street
addresses, directors or authors. French samples keep legal entities only and drop natural persons, sole
traders and companies that restricted diffusion of their registry data.

[SEC Form D: new operating-company filings from EDGAR](https://github.com/hakuitachi/apify-b2b-mcp-n8n-starters/blob/main/examples/sec-form-d-operating-companies.md) is a worked example in the companion [apify-b2b-mcp-n8n-starters](https://github.com/hakuitachi/apify-b2b-mcp-n8n-starters) repository: the latest Form D and Form D/A filings, with pooled funds and amendments set aside, sorted by amount sold.
