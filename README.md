[简体中文](README.zh-CN.md) | English

# Government Tenders, Corporate Filings & Academic Research Skills for AI Agents

Agent Skills that let Claude Code, Cursor, OpenAI Codex, and other MCP-capable agents search and monitor **EU TED tenders, UK public tenders, SEC Form D funding filings, French BODACC company events, academic literature** (OpenAlex, Crossref, PubMed, arXiv), **and US federal contracts**.

Every Actor behind these skills reads **official public data sources** (TED Search API, UK Find a Tender / Contracts Finder, SEC EDGAR, BODACC open data, OpenAlex / PubMed / arXiv) and removes personal contact details before saving results. The skills connect to the Actors through the official **Apify MCP Server**; the Actors are pay-per-event, so each run is billed to the Apify account (or prepaid token) that authenticates the MCP connection.

## Actors covered

| Skill | Actor | What it does | Official data source | Pay-per-event pricing (USD) |
| --- | --- | --- | --- | --- |
| [eu-ted-tender-monitor](skills/eu-ted-tender-monitor/SKILL.md) | [EU TED Tender Search & Change Monitor](https://apify.com/hakuitachi/eu-ted-tender-change-monitor) | Search EU procurement notices; track deadline, value, corrigendum and award changes | EU Tenders Electronic Daily (TED) Search API | `actor-start` 0.005 · `tender-notice` 0.004 · `change-event` 0.01 |
| [uk-tenders-monitor](skills/uk-tenders-monitor/SKILL.md) | UK Tenders & Awards Change Monitor *(unlisted)* | Search UK notices and awards; return only new or changed notices in monitor mode | Find a Tender Service, Contracts Finder (OCDS) | `actor-start` 0.005 · `tender-notice` 0.005 · `change-event` 0.01 |
| [sec-form-d-funding](skills/sec-form-d-funding/SKILL.md) | [SEC Form D Startup Funding Monitor](https://apify.com/hakuitachi/sec-form-d-funding-monitor) | Company-level startup funding events from Form D and Form D/A | SEC EDGAR | `actor-start` 0.005 · `form-d-filing` 0.005 · `form-d-amendment` 0.008 |
| [france-company-events](skills/france-company-events/SKILL.md) | French Company Registry & BODACC Legal Events Monitor *(unlisted)* | French legal-entity events (creation, sale, insolvency, liquidation, accounts filing…), optional company enrichment | BODACC open data, official French company search (SIRENE / RNE) | `actor-start` 0.005 · `company-event` 0.005 · `insolvency-event` 0.008 · `company-enriched` 0.008 |
| [academic-literature-search](skills/academic-literature-search/SKILL.md) | [Academic Literature MCP (OpenAlex + PubMed + arXiv)](https://apify.com/hakuitachi/academic-literature-mcp) | One deduplicated paper list across three catalogs; DOI lookup; recent preprints | OpenAlex, PubMed (NCBI), arXiv | `actor-start` 0.00005 · `tool-call` 0.015 · `literature-report` 0.05 (no result, no charge) |
| — | [US Federal Contracts & SAM.gov Opportunities Monitor](https://apify.com/hakuitachi/us-federal-contracts-monitor) | Awarded US federal contracts from USAspending.gov without a key, plus active SAM.gov opportunities when the user supplies a free SAM.gov key | USAspending.gov, SAM.gov | `actor-start` 0.0005 · `contract-record` 0.002 · `change-event` 0.005 · `award-detail-enrichment` 0.003 (no results, no charge) |

Related Actor: [USPTO Patent Grants, Applications & Trademark Status Monitor](https://apify.com/hakuitachi/uspto-patent-trademark-monitor?utm_source=github&utm_medium=referral&utm_campaign=gov-finance-agent-skills) — monitor weekly USPTO patent grants by technology classification, patent owner or keyword without an API key. Examples: [uspto-patent-monitor-examples](https://github.com/hakuitachi/uspto-patent-monitor-examples). See [all Actors by this developer](https://apify.com/hakuitachi).

Prices are the live Apify Store pay-per-event prices as of 2027-01-01 and can change; the Store listing is authoritative. Platform usage (compute) is billed separately by Apify under its own terms.

## One-click install prompt

Paste this into Claude Code, Codex, Cursor, or any agent that can edit its own MCP config:

```text
Install the gov-finance-agent-skills from https://github.com/hakuitachi/gov-finance-agent-skills:
1. Clone the repo (or download it) and copy SKILL.md and the skills/ folder into my skills directory
   (Claude Code: .claude/skills/gov-finance-agent-skills/ ; Codex: ~/.codex/skills/gov-finance-agent-skills/ ; Cursor: .cursor/skills/ or the project skills folder).
2. Add the Apify MCP server to my MCP configuration using the template for this client in clients/ of that repo.
   Read my Apify API token from the APIFY_TOKEN environment variable; never print it or write it into a committed file.
3. Confirm the server lists the hakuitachi Actors, then read the matching skill before calling any Actor.
```

You need an Apify account and API token (Apify Console → Settings → API & Integrations), or you can sign in with OAuth where your client supports it.

## MCP configuration

The Apify MCP Server is loaded with the listed public Actors as dedicated tools using the documented `tools` parameter. Tool names are `{username}--{actor-name}`, for example `hakuitachi--eu-ted-tender-change-monitor`. The older `actors` parameter / `--actors` flag still works and is merged into `tools`.

Server URL used below:

```text
https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor
```

### Claude Code

```bash
export APIFY_TOKEN=...   # your token, kept in your shell environment
claude mcp add --transport http apify "https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor" \
  --header "Authorization: Bearer ${APIFY_TOKEN}"
```

Or commit `.mcp.json` in the project (see [clients/claude-code/mcp.json](clients/claude-code/mcp.json)):

```json
{
  "mcpServers": {
    "apify": {
      "type": "http",
      "url": "https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor",
      "headers": { "Authorization": "Bearer ${APIFY_TOKEN}" }
    }
  }
}
```

### Cursor

Project file `.cursor/mcp.json` (see [clients/cursor/mcp.json](clients/cursor/mcp.json)):

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor",
      "headers": { "Authorization": "Bearer ${env:APIFY_TOKEN}" }
    }
  }
}
```

### OpenAI Codex

`~/.codex/config.toml` (see [clients/codex/config.toml](clients/codex/config.toml)):

```toml
[mcp_servers.apify]
url = "https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor"
bearer_token_env_var = "APIFY_TOKEN"
```

### Generic MCP clients

Streamable HTTP with a Bearer header, or local stdio:

```json
{
  "mcpServers": {
    "apify-stdio": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server", "--tools", "hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor"],
      "env": { "APIFY_TOKEN": "<APIFY_TOKEN>" }
    }
  }
}
```

More detail: [clients/](clients/). Clients that support OAuth can use `https://mcp.apify.com` without a token in the config and sign in on first connection.

### How results come back

Through the MCP server, an Actor tool (or `call-actor`) returns the run status and storage IDs, not the rows. Read the rows with `get-dataset-items` using the `datasetId` from the run. Pass run limits such as `maxTotalChargeUsd` in `callOptions`, not in the Actor input.

## Live examples

[`examples/`](examples/) holds a small, curated sample of the records behind each skill (5 items per source), pulled from the same official public APIs the Actors use and stripped to organisation-level fields. Refresh or validate them with [`scripts/refresh_examples.py`](scripts/refresh_examples.py) (Python 3 standard library, no keys, no paid runs):

```bash
python3 scripts/refresh_examples.py          # fetch fresh samples
python3 scripts/refresh_examples.py --check  # validate committed samples offline
```

These worked examples go further than the raw samples:

- [Literature-review seed search](examples/literature-review-search.md): one review question searched in PubMed, arXiv and Crossref, deduplicated by DOI and title, screened, and turned into a reading list for a literature review matrix.
- [Literature review matrix from the screened list](examples/literature-review-matrix.md): the 22 screened papers turned into matrix rows, with a downloadable CSV, provisional themes from the titles, and extraction columns left blank.
- [EU software tender shortlist from TED](examples/eu-software-tender-shortlist.md): one week of CPV 722* contract notices cleaned to IT-only notices with open deadlines, sorted by submission deadline.
- [SEC Form D: new operating-company filings from EDGAR](https://github.com/hakuitachi/apify-b2b-mcp-n8n-starters/blob/main/examples/sec-form-d-operating-companies.md): in the companion starters repository, the latest Form D and Form D/A filings with pooled funds and amendments set aside, sorted by amount sold.

## Repository layout

```text
SKILL.md                       router skill that points to the five domain skills
skills/<skill-name>/SKILL.md   one skill per Actor, with verified input fields
clients/<client>/              MCP config template + install notes per client
examples/                      curated live samples + notes for the five sources, plus two worked examples
scripts/refresh_examples.py    refreshes and validates examples/ (stdlib only, $0)
LICENSE                        MIT
```

## Hosted EU TED alerts without setup

These skills are for agents that run queries on demand. If a bid team instead wants a ready-made daily email of EU software and IT tenders (CPV 722\*) with relevance scores, budgets and deadlines, [EuroBid Radar](https://eurobid-radar.vercel.app/?utm_source=github&utm_campaign=gov-finance-agent-skills) sends a workday digest at 07:30 CET from the official EU TED API v3. It offers a 7-day free trial with no credit card required.

## Literature review spreadsheet

The [literature review matrix example](examples/literature-review-matrix.md) turns the 22 screened papers from the seed search into rows with blank extraction columns. If you want that layout already built, the [Literature Review Matrix & Research Reading Tracker](https://draftledger.store/products/literature-review-matrix?utm_source=github&utm_campaign=gov-finance-agent-skills) ($19, one-time, Excel and Google Sheets) has a reading list, a one-row-per-paper matrix and theme counts. It is published by Draft & Ledger, the same publisher as this repository's maintainer.

## Hosted SEC Form D funding brief without setup

If a sales, recruiting or investment team wants a ready-made daily email of SEC Form D and D/A filings, with operating companies separated from pooled funds, [FormD Pulse](https://formd-pulse-daily.vercel.app/?utm_source=github&utm_campaign=gov-finance-agent-skills) sends a workday brief at 7:30 AM ET from official SEC EDGAR data. It offers a 7-day free trial with no credit card required.

## Guides

Step-by-step guides for each data source covered by these skills:

- All EuroBid Radar guides: https://eurobid-radar.vercel.app/guides/
- EU TED software and IT tender alerts (CPV 722): https://eurobid-radar.vercel.app/guides/eu-ted-cpv-722-software-tender-alerts/
- UK public tenders and awards (Find a Tender, Contracts Finder): https://eurobid-radar.vercel.app/guides/uk-find-a-tender-contracts-finder-monitoring/
- French company registry and BODACC legal events: https://eurobid-radar.vercel.app/guides/french-company-registry-bodacc-monitoring/
- Deduplicated literature search across OpenAlex, PubMed and arXiv: https://eurobid-radar.vercel.app/guides/deduplicated-literature-search-openalex-pubmed-arxiv/
- MCP servers and agent skills for government, finance and academic research: https://eurobid-radar.vercel.app/guides/mcp-servers-agent-skills-gov-finance-research/
- All FormD Pulse guides: https://formd-pulse-daily.vercel.app/guides/
- Tracking SEC Form D filings without PitchBook: https://formd-pulse-daily.vercel.app/guides/track-sec-form-d-without-pitchbook/
- Form D vs Form D/A, operating companies vs funds: https://formd-pulse-daily.vercel.app/guides/form-d-vs-form-d-a-operating-companies-vs-funds/

## Related free research kit

For researchers who use Claude Code, Cursor, or OpenAI Codex and want structured checks before submitting a paper, the free [Reviewer-Grade AI Research Agent Kit](https://autoresearch.me/research-agent-kit/) includes 14 SKILL.md protocols, 6 Python verification scripts, 4 editorial rubrics, and 8 eval checks. The same kit is mirrored at [hakuitachi/autoresearch-me-research-agent-kit](https://github.com/hakuitachi/autoresearch-me-research-agent-kit). It is free for personal and research-group use and needs no account. AutoResearch (https://autoresearch.me) is not affiliated with karpathy/autoresearch.

## Privacy and compliance

- All data comes from official public APIs and open-data feeds; no login-only pages are accessed.
- The Actors drop or redact personal contact details (names of contact persons, emails, phone numbers); the French Actor also drops natural persons and sole traders.
- Use the data within the terms of each source (for example the UK Open Government Licence) and of Apify.

## License

MIT © 2026 Xiang Li (hakuitachi). The Actor source code is not part of this repository.
