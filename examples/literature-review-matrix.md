[简体中文](literature-review-matrix.zh-CN.md) | English

# From a screened reading list to a literature review matrix

This worked example starts after the search. [Literature-review seed search](literature-review-search.md)
already turned one review question, how retrieval-augmented generation systems are evaluated, into
22 papers after deduplication and title screening. This page turns those 22 papers into matrix rows
that can be filled in while reading.

It does not repeat the search, and it does not record what any paper found. Findings, methods and
limitations stay blank until the paper has been read.

## Download

[literature-review-matrix.csv](literature-review-matrix/literature-review-matrix.csv) has all 22 papers.
Open it in Excel, Google Sheets or LibreOffice.

| Column | Filled from | State in this file |
| --- | --- | --- |
| paper_id, title, year, venue, doi, found_in, cited_by | The screened reading list | Filled |
| provisional_theme | The title only | Filled, and meant to be revised after reading |
| status | Not started | `To read` |
| research_question, method, data, findings, limitations, key_quote | The paper itself | Blank |

`cited_by` is the Crossref citation count from the source list. It is blank when Crossref was not the source.

## Provisional themes

These labels are a filing system for the first pass, not conclusions about the papers.

| Theme | Papers | Count |
| --- | --- | ---: |
| Reviews and surveys | P01, P02, P19 | 3 |
| Biomedical or clinical systems | P03, P04, P05, P06, P08, P21 | 6 |
| Evaluation frameworks, datasets and unanswerability | P07, P10, P14, P15 | 4 |
| Chunking and embeddings | P09, P12, P22 | 3 |
| Multimodal evaluation | P11, P17, P18 | 3 |
| Other domains | P13, P16, P20 | 3 |

P08, "Retrieval Augmented Generation Evaluation for Health Documents", is filed under biomedical
systems because of the title. After reading, it may belong with evaluation frameworks instead.

## Reading order suggested by the counts

1. Read the three reviews first: P01, P02 and P19.
2. Then read the framework papers: P07, P10, P14 and P15.
3. Read the application themes after that, and move a paper if the full text does not match the title theme.

A theme with three papers can support a short paragraph only if those papers discuss the same question.
It does not show that the theme is settled.

## Check the file

```bash
python3 - <<'PY'
import csv
from collections import Counter
path = "examples/literature-review-matrix/literature-review-matrix.csv"
rows = list(csv.DictReader(open(path, newline="")))
blank = ["research_question", "method", "data", "findings", "limitations", "key_quote"]
assert len(rows) == 22
assert len({r["paper_id"] for r in rows}) == 22
assert all(r[c] == "" for r in rows for c in blank)
assert all(r["status"] == "To read" for r in rows)
print(len(rows), "papers")
print(Counter(r["provisional_theme"] for r in rows))
PY
```

## Spreadsheet option

If you want this layout already built, the
[Literature Review Matrix & Research Reading Tracker](https://draftledger.store/products/literature-review-matrix?utm_source=github&utm_campaign=gov-finance-agent-skills-literature-matrix)
($19, one-time, Excel and Google Sheets) has a Reading List for up to 150 papers, a one-row-per-paper
extraction matrix that looks up citation details by Paper ID, and a theme sheet that counts papers per
theme. It does not import records from databases, so rows are copied in by hand. It is published by
Draft & Ledger, the same publisher as this repository's maintainer.

The CSV is enough if you prefer to keep your own columns.

## Privacy

Only bibliographic metadata is kept: title, year, venue, DOI, source and citation count. Author names
are not copied.
