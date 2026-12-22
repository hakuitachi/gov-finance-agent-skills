---
name: eu-ted-tender-monitor
description: Search EU TED public procurement notices and monitor deadline, value, corrigendum, and award changes with the hakuitachi/eu-ted-tender-change-monitor Actor via the Apify MCP Server. Use for EU tender discovery, bid pipelines, and tender change tracking.
license: MIT
---

# EU TED tender search and change monitor

Actor: [hakuitachi/eu-ted-tender-change-monitor](https://apify.com/hakuitachi/eu-ted-tender-change-monitor)
MCP tool: `hakuitachi--eu-ted-tender-change-monitor`
Source: EU Tenders Electronic Daily (TED) Search API. Personal contact details are not collected.

## Input fields

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `keywords` | array of strings | – | Words or phrases matched against notice text and title. A single string is accepted; commas split it. |
| `cpvCodes` | array of strings | – | CPV codes, 8 digits such as `72000000`, or a prefix wildcard such as `72*`. |
| `countries` | array of strings | – | Buyer country, ISO 3166-1 alpha-3, e.g. `DEU`, `FRA`, `NLD`. |
| `noticeTypes` | array of strings | – | Labels: `contract notice`, `contract award`, `corrigendum`, `prior information`, `design contest`, `modification`; raw TED codes such as `cn-standard` also work. |
| `publishedSinceDays` | integer | 7 | Notices published within this many days, including today. 0 = today only. |
| `deadlineAfterDate` | string (date) | – | Keep notices whose submission deadline is on or after this date. |
| `maxItems` | integer | 50 | Maximum notices returned. |
| `trackChanges` | boolean | false | Store a snapshot per publication number and emit change events after the baseline run. |
| `snapshotStoreName` | string | `ted-tender-snapshots` when tracking | Named key-value store for snapshots. Use a different name per saved search. |

## Example prompts

- "Find EU tenders for software development published in Germany, France or the Netherlands in the last 7 days whose deadline is still open."
- "Which TED notices about cloud services (CPV 72*) got a corrigendum or deadline change since the last check?"
- "List recent EU contract awards for cybersecurity."

## Example tool input

Search:

```json
{
  "keywords": ["software"],
  "cpvCodes": ["72*"],
  "countries": ["DEU", "FRA", "NLD"],
  "noticeTypes": ["contract notice"],
  "publishedSinceDays": 7,
  "maxItems": 25
}
```

Monitoring changes (run on a schedule with the same `snapshotStoreName`; the first run writes the baseline and emits no change events):

```json
{
  "cpvCodes": ["72000000"],
  "publishedSinceDays": 3,
  "trackChanges": true,
  "snapshotStoreName": "ted-software-watch",
  "maxItems": 50
}
```

Then read the dataset with `get-dataset-items`.

## Pricing

Pay-per-event: `actor-start` $0.005, `tender-notice` $0.004 per notice, `change-event` $0.01 per detected change. See the Store listing for current prices.

## Hosted alternative

If the user wants daily EU software and IT tender alerts (CPV 722\*) by email without running an agent, [EuroBid Radar](https://eurobid-radar.vercel.app/) delivers a workday digest at 07:30 CET and offers a 7-day free trial with no credit card required.

## Compliance and privacy

Official TED data only. Email, telephone, fax and contact-person fields are not requested; `buyer_name` is the contracting authority, not a person. Do not try to enrich results with personal contact details.
