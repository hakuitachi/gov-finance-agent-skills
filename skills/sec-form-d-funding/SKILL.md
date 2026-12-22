---
name: sec-form-d-funding
description: Find and monitor US startup and private funding events from SEC Form D and Form D/A filings with the hakuitachi/sec-form-d-funding-monitor Actor via the Apify MCP Server. Use for funding lead lists, investor research, and new-filing alerts.
license: MIT
---

# SEC Form D startup funding monitor

Actor: [hakuitachi/sec-form-d-funding-monitor](https://apify.com/hakuitachi/sec-form-d-funding-monitor)
MCP tool: `hakuitachi--sec-form-d-funding-monitor`
Source: SEC EDGAR. Each row is one company-level funding event: issuer, city and state, industry, offering size, amount sold, investor count, and claimed federal exemptions.

## Input fields

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `mode` | string | `search` | `search` reads a date range; `monitor` remembers accession numbers and returns only new filings and amendments on later runs. |
| `dateFrom` | string (YYYY-MM-DD) | – | Inclusive start date. Empty = three calendar days ago, including today. |
| `dateTo` | string (YYYY-MM-DD) | – | Inclusive end date. Empty = today. |
| `industries` | array of strings | – | Industry phrases such as `Technology` or `Biotechnology`, matched as whole words. |
| `states` | array of strings | – | Two-letter US state or country codes such as `CA`, `NY`, `DE`; matches business state or state of incorporation. |
| `minAmountSold` | integer | – | Keep filings whose total amount sold is at least this many USD. |
| `excludeFunds` | boolean | false | Omit pooled investment funds, hedge funds, private equity and venture capital funds. |
| `includeAmendments` | boolean | true | Include Form D/A amendments; turn off for original Form D only. |
| `maxResults` | integer | 50 | Maximum funding events saved in one run. |
| `monitorStoreName` | string | `sec-form-d-monitor-state` | Named key-value store of seen accession numbers. Use the same name each time. |

## Example prompts

- "Which technology startups in California filed a Form D this week with at least $1M sold?"
- "List new biotech Form D filings from the last three days, excluding funds."
- "Alert me to new Form D filings and amendments for operating companies in New York."

## Example tool input

```json
{
  "mode": "search",
  "industries": ["Technology"],
  "states": ["CA"],
  "minAmountSold": 1000000,
  "excludeFunds": true,
  "maxResults": 25
}
```

Monitor mode:

```json
{
  "mode": "monitor",
  "excludeFunds": true,
  "monitorStoreName": "sec-form-d-operating-companies",
  "maxResults": 50
}
```

Then read the dataset with `get-dataset-items`.

## Pricing

Pay-per-event: `actor-start` $0.005, `form-d-filing` $0.005 per original Form D, `form-d-amendment` $0.008 per Form D/A. Filtered-out filings are not charged. See the Store listing for current prices.

## Compliance and privacy

EDGAR is a public filing system; the Actor identifies itself and limits its request rate. Output is company-level and personal information is removed. Form D data is not investment advice.
