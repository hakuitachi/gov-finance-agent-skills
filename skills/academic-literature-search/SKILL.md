---
name: academic-literature-search
description: Search OpenAlex, PubMed, and arXiv in one call and get a single deduplicated paper list, look up a paper by DOI, or list recent preprints, using the hakuitachi/academic-literature-mcp Actor via the Apify MCP Server.
license: MIT
---

# Academic literature search (OpenAlex + PubMed + arXiv)

Actor: [hakuitachi/academic-literature-mcp](https://apify.com/hakuitachi/academic-literature-mcp)
MCP tool: `hakuitachi--academic-literature-mcp`
Source: official public APIs of OpenAlex, PubMed (NCBI) and arXiv. No Google Scholar scraping and no paywall bypass.

## Input fields

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `action` | string | `search_papers` | `search_papers`, `get_paper_by_doi`, or `get_recent_preprints`. |
| `query` | string | – | Search text, max 500 characters. Required for `search_papers`; optional for `get_recent_preprints`; ignored for `get_paper_by_doi`. |
| `doi` | string | – | DOI id for `get_paper_by_doi`, e.g. `10.1038/nature14539`. Pass the id only. |
| `sources` | array of strings | `["openalex", "pubmed", "arxiv"]` | Any of `openalex`, `pubmed`, `arxiv`. A rate-limited catalog is reported; the others are still returned. |
| `yearFrom` | integer | – | First publication year, 1800–2100. |
| `yearTo` | integer | – | Last publication year, 1800–2100; must be >= `yearFrom`. |
| `openAccessOnly` | boolean | false | Keep open-access records. |
| `sortBy` | string | `relevance` | `relevance`, `date`, or `citations` (citation counts from OpenAlex). |
| `maxResultsPerSource` | integer | 10 | Records requested per catalog; values above 50 are capped at 50. |

## Example prompts

- "Find recent open-access papers on federated transfer learning for fault diagnosis since 2023."
- "Look up DOI 10.1038/nature14539."
- "What are the newest arXiv preprints on remaining useful life prediction?"

## Example tool input

```json
{
  "action": "search_papers",
  "query": "federated transfer learning fault diagnosis",
  "sources": ["openalex", "arxiv"],
  "yearFrom": 2023,
  "openAccessOnly": true,
  "sortBy": "citations",
  "maxResultsPerSource": 10
}
```

DOI lookup:

```json
{ "action": "get_paper_by_doi", "doi": "10.1038/nature14539" }
```

Then read the dataset with `get-dataset-items`.

## Pricing

Pay-per-event: `actor-start` $0.005 plus `tool-call` $0.02 per search, DOI lookup or recent-preprint call. See the Store listing for current prices.

## Compliance and privacy

Official public academic APIs only. Author names are limited to those the catalogs already publish on the work. Respect each paper's license when downloading full text.
