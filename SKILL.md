---
name: gov-finance-agent-skills
description: Router for government tender, corporate filing, and academic literature lookups through the Apify MCP Server. Use when the user asks about EU TED or UK public tenders, SEC Form D startup funding, French BODACC company events, or papers from OpenAlex, PubMed, and arXiv.
license: MIT
---

# Government, finance and research skills

Pick the domain skill that matches the request, read it, then call the matching Actor tool exposed by the Apify MCP Server.

| Request is about | Skill | MCP tool |
| --- | --- | --- |
| EU public procurement, TED notices, tender deadline/corrigendum/award changes | [skills/eu-ted-tender-monitor/SKILL.md](skills/eu-ted-tender-monitor/SKILL.md) | `hakuitachi--eu-ted-tender-change-monitor` |
| UK public tenders and contract awards | [skills/uk-tenders-monitor/SKILL.md](skills/uk-tenders-monitor/SKILL.md) | `hakuitachi--uk-tenders-change-monitor` |
| US startup / private funding rounds filed on SEC Form D | [skills/sec-form-d-funding/SKILL.md](skills/sec-form-d-funding/SKILL.md) | `hakuitachi--sec-form-d-funding-monitor` |
| French company legal events: creations, sales, insolvency, liquidation, accounts | [skills/france-company-events/SKILL.md](skills/france-company-events/SKILL.md) | `hakuitachi--france-company-events-monitor` |
| Academic papers, DOI lookup, recent preprints | [skills/academic-literature-search/SKILL.md](skills/academic-literature-search/SKILL.md) | `hakuitachi--academic-literature-mcp` |
| US federal awarded contracts and SAM.gov opportunities | [US Federal Contracts & SAM.gov Opportunities Monitor](https://apify.com/hakuitachi/us-federal-contracts-monitor) | `hakuitachi--us-federal-contracts-monitor` |

## Shared rules

1. Use only input field names listed in the domain skill. They match the Actor's published input schema.
2. Keep `maxItems` / `maxResults` / `maxResultsPerSource` small for exploratory questions; Actors are pay-per-event.
3. After the Actor run, read rows with `get-dataset-items` using the `datasetId` returned by the run.
4. For recurring monitoring, keep the same snapshot/state store name across runs so the Actor can compare against what it has already seen.
5. If the Apify MCP Server is not connected, tell the user how to connect it (see README.md and clients/) instead of guessing results.
