# Literature-review seed search: evaluating retrieval-augmented generation

A worked example for the [academic-literature-search](../skills/academic-literature-search/SKILL.md) skill.
It turns one review question into a deduplicated reading list that can be screened and copied into a
literature review matrix. It complements [academic-literature.json](academic-literature.json), which only
shows raw sample records for one query.

**Review question:** How are retrieval-augmented generation (RAG) systems evaluated, and which
evaluation methods, benchmarks and surveys exist since 2023?

**Search date:** 2026-12-28T03:43:40+00:00 (UTC).

## Why this is not an Actor run

The records below were fetched directly from official, keyless public APIs with the Python standard
library. No Apify token and no paid Actor run were used. The
[academic-literature-mcp](https://apify.com/hakuitachi/academic-literature-mcp) Actor searches OpenAlex,
PubMed and arXiv in one call and deduplicates the result; Actor runs are pay-per-event. OpenAlex was not
queried for this snapshot because the shared keyless daily budget for this client was exhausted
(HTTP 429). Crossref was used as the third catalog instead, so the snapshot still covers biomedical
literature, preprints and publisher metadata.

## Queries

| Catalog | Query | Records matched | Records read |
| --- | --- | --- | --- |
| PubMed E-utilities | `"retrieval-augmented generation"[Title/Abstract] AND evaluation[Title/Abstract] AND 2023:2026[pdat]`, sorted by relevance | 511 | 20 |
| arXiv API | `all:"retrieval augmented generation" AND all:evaluation`, sorted by relevance | 3275 | 20 |
| Crossref REST API | `query.title=retrieval augmented generation evaluation`, `from-pub-date:2023-01-01`; kept only titles that mention retrieval-augmented generation, and dropped books and front matter | 794611 | 39 |

## Deduplication and screening

1. Normalise DOIs (lowercase, strip `https://doi.org/`). Records without a DOI in arXiv get the arXiv DOI `10.48550/arXiv.<id>`.
2. Merge records that share a DOI, then records whose normalised titles are identical. When a preprint and its published version match by title, keep the publisher DOI.
3. Screen titles: keep a record only if the title mentions retrieval-augmented generation **and** evaluation, a benchmark, a systematic review or a survey.

Result of this snapshot: 58 records read, 56 unique after deduplication, 22 kept after title screening.
Two papers were found by both arXiv and Crossref and merged: *Ragas: Automated Evaluation of Retrieval Augmented Generation* and *Unanswerability Evaluation for Retrieval Augmented Generation*.

Title screening is only a first pass. Records that discuss RAG evaluation without those words in the
title (for example the TREC 2025 RAG Track overview) are dropped here and should be recovered by
citation chasing or a broader query. Relevance still has to be judged from the abstract and full text.

## Screened reading list

"Cited by" is the Crossref `is-referenced-by-count` and is blank when Crossref was not the source.
Author names are omitted.

| Paper ID | Title | Year | Venue | DOI | Found in | Cited by |
| --- | --- | --- | --- | --- | --- | --- |
| P01 | Improving large language model applications in biomedicine with retrieval-augmented generation: a systematic review, meta-analysis, and clinical development guidelines | 2025 | J Am Med Inform Assoc | 10.1093/jamia/ocaf008 | pubmed |  |
| P02 | Retrieval augmented generation for large language models in healthcare: A systematic review | 2025 | PLOS Digit Health | 10.1371/journal.pdig.0000877 | pubmed |  |
| P03 | The Development and Evaluation of a Retrieval-Augmented Generation Large Language Model Virtual Assistant for Postoperative Instructions | 2025 | Bioengineering (Basel) | 10.3390/bioengineering12111219 | pubmed |  |
| P04 | Development and Evaluation of a Retrieval-Augmented Generation System for Radiology Guidelines | 2026 | J Imaging Inform Med | 10.1007/s10278-025-01835-6 | pubmed |  |
| P05 | An antibiotic chatbot: Evaluation of a retrieval-augmented generation approach for providing guideline-based antimicrobial advice | 2026 | J Infect | 10.1016/j.jinf.2026.106789 | pubmed |  |
| P06 | Development and Evaluation of a Retrieval-Augmented Generation-Based Electronic Medical Record Chatbot System | 2025 | Healthc Inform Res | 10.4258/hir.2025.31.3.218 | pubmed |  |
| P07 | Ragas: Automated Evaluation of Retrieval Augmented Generation | 2023 | Proceedings of the 18th Conference of the European Chapter of the Association for Computational Linguistics: System Demonstrations | 10.18653/v1/2024.eacl-demo.16 | arxiv + crossref | 935 |
| P08 | Retrieval Augmented Generation Evaluation for Health Documents | 2025 | European Commission, Ispra, 2024, JRC138904 | 10.48550/arxiv.2505.04680 | arxiv |  |
| P09 | Evaluating Chunking Strategies for Retrieval-Augmented Generation on Academic Texts | 2026 | arXiv | 10.48550/arxiv.2607.01852 | arxiv |  |
| P10 | Retrieval Augmented Generation Systems: Automatic Dataset Creation, Evaluation and Boolean Agent Setup | 2024 | arXiv | 10.48550/arxiv.2403.00820 | arxiv |  |
| P11 | Seeing Through the MiRAGE: Evaluating Multimodal Retrieval Augmented Generation | 2025 | arXiv | 10.48550/arxiv.2510.24870 | arxiv |  |
| P12 | Beyond Benchmarks: Evaluating Embedding Model Similarity for Retrieval Augmented Generation Systems | 2024 | arXiv | 10.48550/arxiv.2407.08275 | arxiv |  |
| P13 | A Systematic Evaluation of Retrieval-Augmented Generation and Language Models for Space Operations | 2026 | arXiv | 10.48550/arxiv.2605.27444 | arxiv |  |
| P14 | Unanswerability Evaluation for Retrieval Augmented Generation | 2024 | Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers) | 10.18653/v1/2025.acl-long.415 | arxiv + crossref | 12 |
| P15 | OmniBench-RAG: A Multi-Domain Evaluation Platform for Retrieval-Augmented Generation Tools | 2025 | arXiv | 10.48550/arxiv.2508.05650 | arxiv |  |
| P16 | LRAGE: Legal Retrieval Augmented Generation Evaluation Tool | 2025 | arXiv | 10.48550/arxiv.2504.01840 | arxiv |  |
| P17 | RAG-Check: Evaluating Multimodal Retrieval Augmented Generation Performance | 2025 | arXiv | 10.48550/arxiv.2501.03995 | arxiv |  |
| P18 | Multimodal Retrieval Augmented Generation Evaluation Benchmark | 2024 | 2024 IEEE 99th Vehicular Technology Conference (VTC2024-Spring) | 10.1109/vtc2024-spring62846.2024.10683437 | crossref | 7 |
| P19 | Evaluation of Retrieval-Augmented Generation: A Survey | 2025 | Communications in Computer and Information Science | 10.1007/978-981-96-1024-2_8 | crossref | 198 |
| P20 | Text Re-identification Evaluation with Retrieval-Augmented Generation | 2026 | Lecture Notes in Computer Science | 10.1007/978-3-032-37976-4_24 | crossref | 0 |
| P21 | Retrieval-Augmented Generation for Pharmacopoeia: Application and Evaluation | 2024 | 2024 International Conference on AI x Data and Knowledge Engineering (AIxDKE) | 10.1109/aixdke63520.2024.00032 | crossref | 0 |
| P22 | Performance Evaluation of Vector Embeddings with Retrieval-Augmented Generation | 2024 | 2024 9th International Conference on Computer and Communication Systems (ICCCS) | 10.1109/icccs61882.2024.10603291 | crossref | 24 |

## From reading list to literature review matrix

The table uses the same columns a reading list needs: Paper ID, title, year, venue, DOI / link.
Copy each row into the Reading List of a literature review matrix, set Status to `To read`, and add a
theme such as `automatic metrics`, `benchmarks`, `healthcare evaluation` or `surveys`. Then fill one
matrix row per paper with the research question, method, data, findings and limitations.

If you want a ready-made spreadsheet for that step, the
[Literature Review Matrix & Research Reading Tracker](https://draftledger.store/products/literature-review-matrix?utm_source=github&utm_campaign=gov-finance-agent-skills-literature-example)
($19, one-time, Excel and Google Sheets) has a Reading List for up to 150 papers, a one-row-per-paper
extraction matrix and theme coverage counts. It does not import records from databases, so rows are
copied in by hand. It is published by Draft & Ledger, the same publisher as this repository's maintainer.

The next step, with a CSV of all 22 papers and blank extraction columns, is
[From a screened reading list to a literature review matrix](literature-review-matrix.md).

To check the DOIs in the finished reference list before submission, see
[CiteCheck for BibTeX](https://draftledger.store/products/citecheck-bibtex?utm_source=github&utm_campaign=gov-finance-agent-skills-literature-example).

## Reproduce this snapshot

The script is standard-library Python 3 and needs no keys:

```bash
python3 examples/literature-review-search/build_seed_list.py
```

It writes the merged records as JSON. Search results change over time, so a later run will not match
this snapshot exactly.

## Run the same search through an agent

Connect the Apify MCP Server as described in the [root README](../README.md#mcp-configuration), then ask:

```text
Use the academic-literature-search skill to search "retrieval augmented generation evaluation"
in OpenAlex, PubMed and arXiv, published since 2023, sorted by relevance, 20 results per source.
Deduplicate by DOI, keep titles about RAG evaluation, and return Paper ID, title, year, venue and DOI.
```

## Privacy

Only bibliographic metadata is kept: title, year, venue, DOI, identifiers and citation counts.
Author names are not copied.
