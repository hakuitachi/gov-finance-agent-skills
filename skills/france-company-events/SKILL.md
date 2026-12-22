---
name: france-company-events
description: Track French legal-entity events (creations, modifications, sales, insolvency, liquidation, strike-offs, accounts filings) from BODACC, optionally enriched with official company data, using the hakuitachi/france-company-events-monitor Actor via the Apify MCP Server.
license: MIT
---

# French company registry and BODACC legal events monitor

Actor: [hakuitachi/france-company-events-monitor](https://apify.com/hakuitachi/france-company-events-monitor)
MCP tool: `hakuitachi--france-company-events-monitor`
Source: BODACC legal announcements open data; optional enrichment from the official French company search (SIRENE / RNE data). Legal entities only: natural persons and sole traders are dropped.

## Input fields

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `mode` | string | `search` | `search` returns matching announcements; `monitor` remembers processed announcement identifiers and emits only new ones. |
| `maxResults` | integer | 50 | Maximum legal-entity events to emit. |
| `department` | string | – | One French department code such as `75`, `2A`, `974`. Empty = all departments. |
| `departments` | array of strings | – | Additional department codes, combined with `department`. |
| `nafPrefixes` | array of strings | – | Keep companies whose NAF code starts with one of these prefixes, e.g. `62` or `62.01`. Applied after the company lookup. |
| `eventTypes` | array of strings | – | Any of `creation`, `modification`, `sale`, `insolvency_opening`, `insolvency_judgment`, `liquidation`, `radiation`, `accounts_filing`. Empty = all. |
| `dateFrom` | string (date) | – | First publication date, inclusive. If both dates are empty, search uses the last 14 days and monitor the last 31 days. |
| `dateTo` | string (date) | – | Last publication date, inclusive. |
| `watchlistSirens` | array of strings | – | Legal-entity SIRENs to watch; at most 25. |
| `enrichCompanies` | boolean | false | Attach NAF, workforce size band, administrative status, creation date and public financial aggregates. |
| `includeFinancials` | boolean | true | With enrichment, include public revenue and net income by year. |
| `stateStoreName` | string | `france-company-events-state` | Named key-value store used by monitor mode. |
| `stateKey` | string | `processed-announcement-ids` | Key inside that store holding processed announcement identifiers. |

## Example prompts

- "List insolvency openings and liquidations in Paris (75) published this week."
- "Show newly created software companies (NAF 62) in Lyon and the Rhône department."
- "Watch these SIRENs and tell me about new BODACC announcements: ..."

## Example tool input

```json
{
  "mode": "search",
  "department": "75",
  "eventTypes": ["insolvency_opening", "insolvency_judgment", "liquidation"],
  "maxResults": 25
}
```

Monitor mode with a SIREN watchlist and enrichment:

```json
{
  "mode": "monitor",
  "watchlistSirens": ["552032534"],
  "enrichCompanies": true,
  "stateStoreName": "france-watchlist-state",
  "maxResults": 50
}
```

(The SIREN above is only an example of the 9-digit format; replace it with the companies to watch.)

Then read the dataset with `get-dataset-items`.

## Pricing

Pay-per-event: `actor-start` $0.005, `company-event` $0.005 per emitted event, `insolvency-event` $0.008 per insolvency/receivership/liquidation event (in addition to the company event), `company-enriched` $0.008 per attached profile when enrichment is enabled. See the Store listing for current prices.

## Compliance and privacy

Only legal entities are kept. Street addresses, director lists and judgment free text are never written to the dataset. Do not use results to profile individuals.
