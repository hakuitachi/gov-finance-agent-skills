# 从筛选后的阅读清单到文献综述矩阵

[English](literature-review-matrix.md) | 简体中文

这个完整示例从检索之后开始。[文献综述种子检索](literature-review-search.md)已经把一个综述问题——检索增强生成系统如何被评估——在去重和标题筛选后整理成 22 篇论文。本页把这 22 篇论文转成可以在阅读时填写的矩阵行。

它不重复检索，也不记录任何论文的发现。研究发现、方法和局限性在读过该论文之前保持空白。

## 下载

[literature-review-matrix.csv](literature-review-matrix/literature-review-matrix.csv) 包含全部 22 篇论文。可用 Excel、Google Sheets 或 LibreOffice 打开。论文标题和表中数据保持原文，未翻译。

| 列 | 填写来源 | 本文件中的状态 |
| --- | --- | --- |
| paper_id, title, year, venue, doi, found_in, cited_by | 筛选后的阅读清单 | 已填写 |
| provisional_theme | 仅根据标题 | 已填写，阅读后应再修订 |
| status | 尚未开始 | `To read` |
| research_question, method, data, findings, limitations, key_quote | 论文本身 | 空白 |

`cited_by` 是来源清单中的 Crossref 被引次数。如果来源不是 Crossref，该列为空。

## 暂定主题

这些标签只是第一轮阅读的归类方式，不是对这些论文的结论。

| 主题 | 论文 | 数量 |
| --- | --- | ---: |
| Reviews and surveys | P01, P02, P19 | 3 |
| Biomedical or clinical systems | P03, P04, P05, P06, P08, P21 | 6 |
| Evaluation frameworks, datasets and unanswerability | P07, P10, P14, P15 | 4 |
| Chunking and embeddings | P09, P12, P22 | 3 |
| Multimodal evaluation | P11, P17, P18 | 3 |
| Other domains | P13, P16, P20 | 3 |

P08，“Retrieval Augmented Generation Evaluation for Health Documents”，因为标题被归入生物医学系统。读过之后，它可能更适合归入评估框架。

## 按数量建议的阅读顺序

1. 先读三篇综述：P01、P02 和 P19。
2. 然后读框架类论文：P07、P10、P14 和 P15。
3. 之后再读应用主题；如果全文与标题主题不符，就调整该论文的归类。

一个只有三篇论文的主题，只有在这些论文讨论同一个问题时，才足以支撑一小段文字。这并不说明该主题已经有定论。

## 检查文件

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

## 表格选项

如果希望直接使用已经搭好的这一版式，[Literature Review Matrix & Research Reading Tracker](https://draftledger.store/products/literature-review-matrix?utm_source=github&utm_medium=referral&utm_campaign=gov-finance-zh)（19 美元，一次性购买，Excel 和 Google Sheets）包含最多 150 篇论文的阅读清单、每篇论文一行并按 Paper ID 查找书目信息的提取矩阵，以及按主题统计论文数量的主题表。它不会从数据库导入记录，因此需要手工复制行。该商品目前为英文。它由 Draft & Ledger 发布，与本仓库维护者属于同一发布方。

如果更希望保留自己的列，使用这份 CSV 就够了。

## 隐私

只保留书目元数据：标题、年份、出版物、DOI、来源和被引次数。不复制作者姓名。
