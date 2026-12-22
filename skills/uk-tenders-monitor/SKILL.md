---
name: uk-tenders-monitor
description: Search UK public procurement notices and awards from Find a Tender Service and Contracts Finder, and return only new or changed notices in monitor mode, with the hakuitachi/uk-tenders-change-monitor Actor via the Apify MCP Server.
license: MIT
---

# UK tenders and awards change monitor

Actor: [hakuitachi/uk-tenders-change-monitor](https://apify.com/hakuitachi/uk-tenders-change-monitor)
MCP tool: `hakuitachi--uk-tenders-change-monitor`
Source: Find a Tender Service and Contracts Finder (OCDS feeds). Organization-level fields only; personal contact details are removed.

## Input fields

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `sources` | string | `both` | `both`, `fts` (Find a Tender Service) or `cf` (Contracts Finder). `both` deduplicates by OCID. |
| `mode` | string | `search` | `search` returns matching notices; `monitor` returns only new or changed notices compared with saved snapshots. |
| `updatedFrom` | string | – | ISO-8601 date or datetime in UTC. Empty = three days before `updatedTo` (or before now). |
| `updatedTo` | string | – | ISO-8601 date or datetime in UTC. Empty = current UTC time. |
| `keywords` | array of strings | [] | Case-insensitive words or phrases in title or description; any match keeps the notice. |
| `cpvPrefixes` | array of strings | [] | CPV prefixes such as `72` or `48`. |
| `stages` | array of strings | [] | OCDS stages or tags such as `planning`, `tender`, `award`, `contract`. |
| `maxResults` | integer | 50 | Maximum notices saved after deduplication; newest kept. |
| `monitorStoreName` | string | `uk-tenders-monitor-state` | Named key-value store for monitor snapshots. Keep the same name across runs. |

## Example prompts

- "Show UK tenders for software updated in the last three days."
- "What new or changed UK contract awards for IT services appeared since yesterday?"
- "Find Contracts Finder notices mentioning 'data platform'."

## Example tool input

```json
{
  "sources": "both",
  "mode": "search",
  "keywords": ["software"],
  "cpvPrefixes": ["72"],
  "stages": ["tender"],
  "maxResults": 25
}
```

Monitor mode:

```json
{
  "mode": "monitor",
  "cpvPrefixes": ["72"],
  "monitorStoreName": "uk-it-tenders-watch",
  "maxResults": 50
}
```

Then read the dataset with `get-dataset-items`.

## Pricing

Pay-per-event: `actor-start` $0.005, `tender-notice` $0.005 per notice, `change-event` $0.01 per new or changed notice in monitor mode. Unchanged notices in monitor mode are not charged. See the Store listing for current prices.

## Compliance and privacy

Notices are Crown copyright under the Open Government Licence. Contact names, emails, phone numbers and street addresses are not copied; emails or phone numbers inside free text are redacted.
