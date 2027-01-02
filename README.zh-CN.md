# 面向 AI 智能体的政府招标、企业申报与学术文献技能

[English](README.md) | 简体中文

## 学术文献检索与文献综述矩阵

如果你要做文献综述，可以先用学术文献检索，再把筛选后的论文整理成矩阵。

- 技能：[academic-literature-search](skills/academic-literature-search/SKILL.md)
- Actor：[Academic Literature MCP（OpenAlex + PubMed + arXiv）](https://apify.com/hakuitachi/academic-literature-mcp)
- 作用：一次检索三个公开目录，得到一份去重后的论文列表；也可按 DOI 查找，或列出近期预印本。
- 数据来源：OpenAlex、PubMed（NCBI）、arXiv 的官方公开 API。
- 当前按事件计费（美元）：`actor-start` 0.005，`tool-call` 0.02。一次检索、一次 DOI 查找或一次近期预印本调用，各计一次 `tool-call`。

已有示例：[从筛选后的阅读清单到文献综述矩阵](examples/literature-review-matrix.zh-CN.md)。该示例承接[文献综述种子检索](examples/literature-review-search.md)：围绕“检索增强生成（RAG）系统如何被评估”这一问题，在去重和标题筛选后得到 **22 篇论文**，再把这 22 篇转成矩阵行。可下载的 CSV 为 [literature-review-matrix.csv](examples/literature-review-matrix/literature-review-matrix.csv)，可用 Excel、Google Sheets 或 LibreOffice 打开。

CSV 中已填写书目信息（paper_id、title、year、venue、doi、found_in、cited_by）、仅根据标题给出的暂定主题，以及状态 `To read`。research_question、method、data、findings、limitations、key_quote 留空，等读过论文后再填写。示例只保留书目元数据，不复制作者姓名。

如果希望直接使用已经搭好的表格，可购买 [Literature Review Matrix & Research Reading Tracker](https://draftledger.store/products/literature-review-matrix?utm_source=github&utm_medium=referral&utm_campaign=gov-finance-zh)：**19 美元，一次性购买**，适用于 Excel 和 Google Sheets。它包含最多 150 篇论文的阅读清单、每篇论文一行并按 Paper ID 查找书目信息的提取矩阵，以及按主题统计论文数量的主题表。它不会从数据库导入记录，需要手工复制行。该商品由 Draft & Ledger 发布，与本仓库维护者属于同一发布方。

**该商品目前为英文。**

这些技能让 Claude Code、Cursor、OpenAI Codex 以及其他支持 MCP 的智能体，检索和监测 **欧盟 TED 招标、英国公共招标、SEC Form D 融资申报、法国 BODACC 企业事件，以及学术文献**（OpenAlex、Crossref、PubMed、arXiv）。

这些技能背后的每个 Actor 都读取**官方公开数据源**（TED Search API、英国 Find a Tender / Contracts Finder、SEC EDGAR、BODACC 开放数据、OpenAlex / PubMed / arXiv），并在保存结果前去除个人联系方式。技能通过官方 **Apify MCP Server** 连接这些 Actor。Actor 按事件计费，每次运行记在用于认证 MCP 连接的 Apify 账户（或预付 token）上。

## 覆盖的 Actor

| 技能 | Actor | 作用 | 官方数据源 | 按事件计费（美元） |
| --- | --- | --- | --- | --- |
| [academic-literature-search](skills/academic-literature-search/SKILL.md) | [Academic Literature MCP (OpenAlex + PubMed + arXiv)](https://apify.com/hakuitachi/academic-literature-mcp) | 跨三个目录得到一份去重论文列表；按 DOI 查找；列出近期预印本 | OpenAlex、PubMed（NCBI）、arXiv | `actor-start` 0.00005 · `tool-call` 0.015 · `literature-report` 0.05 (no result, no charge) |
| [eu-ted-tender-monitor](skills/eu-ted-tender-monitor/SKILL.md) | [EU TED Tender Search & Change Monitor](https://apify.com/hakuitachi/eu-ted-tender-change-monitor) | 检索欧盟采购公告；跟踪截止日期、金额、更正和授标变化 | EU Tenders Electronic Daily (TED) Search API | `actor-start` 0.005 · `tender-notice` 0.004 · `change-event` 0.01 |
| [uk-tenders-monitor](skills/uk-tenders-monitor/SKILL.md) | UK Tenders & Awards Change Monitor *(unlisted)* | 检索英国公告和授标；监测模式下只返回新增或有变化的公告 | Find a Tender Service、Contracts Finder（OCDS） | `actor-start` 0.005 · `tender-notice` 0.005 · `change-event` 0.01 |
| [sec-form-d-funding](skills/sec-form-d-funding/SKILL.md) | [SEC Form D Startup Funding Monitor](https://apify.com/hakuitachi/sec-form-d-funding-monitor) | 从 Form D 和 Form D/A 得到公司层面的初创融资事件 | SEC EDGAR | `actor-start` 0.005 · `form-d-filing` 0.005 · `form-d-amendment` 0.008 |
| [france-company-events](skills/france-company-events/SKILL.md) | French Company Registry & BODACC Legal Events Monitor *(unlisted)* | 法国法人事件（设立、出售、破产、清算、账目申报等），可选公司信息补充 | BODACC 开放数据、法国官方企业检索（SIRENE / RNE） | `actor-start` 0.005 · `company-event` 0.005 · `insolvency-event` 0.008 · `company-enriched` 0.008 |
| — | [US Federal Contracts & SAM.gov Opportunities Monitor](https://apify.com/hakuitachi/us-federal-contracts-monitor) | 无需密钥即可查询 USAspending.gov 已授予的美国联邦合同；用户自带免费 SAM.gov key 时可查询正在招标的公告 | USAspending.gov、SAM.gov | `actor-start` 0.0005 · `contract-record` 0.002 · `change-event` 0.005 · `award-detail-enrichment` 0.003（无结果不收费） |

相关 Actor：[USPTO 专利与商标监控](https://apify.com/hakuitachi/uspto-patent-trademark-monitor?utm_source=github&utm_medium=referral&utm_campaign=gov-finance-agent-skills) — 无需 API key，可按技术分类、专利权人或关键词监控 USPTO 每周新授权专利。示例：[uspto-patent-monitor-examples](https://github.com/hakuitachi/uspto-patent-monitor-examples)。查看[该开发者的全部 Actor](https://apify.com/hakuitachi)。

以上价格于 2027-01-01 通过 Apify 公开接口核对，与英文 README 所列一致，之后可能变化；以 Store 页面为准。平台用量（计算资源）由 Apify 按其自身条款另行计费。

## 安装步骤

需要一个 Apify 账户和 API token（Apify Console → Settings → API & Integrations）。如果客户端支持 OAuth，也可以用 OAuth 登录。

1. 克隆或下载本仓库：

```bash
git clone https://github.com/hakuitachi/gov-finance-agent-skills.git
```

2. 把 `SKILL.md` 和 `skills/` 目录复制到所用客户端的技能目录：
   - Claude Code：`.claude/skills/gov-finance-agent-skills/`
   - Codex：`~/.codex/skills/gov-finance-agent-skills/`
   - Cursor：`.cursor/skills/` 或项目的技能目录
3. 按下面“MCP 配置”一节，或按仓库 `clients/` 中对应客户端的模板，把 Apify MCP Server 加入 MCP 配置。
4. 从环境变量 `APIFY_TOKEN` 读取 Apify API token。不要打印它，也不要把它写进会提交的文件。
5. 确认服务器列出了 hakuitachi 的 Actor，并在调用任何 Actor 之前阅读对应技能说明。

也可以把下面这段话粘贴到 Claude Code、Codex、Cursor，或任何能修改自身 MCP 配置的智能体中：

```text
Install the gov-finance-agent-skills from https://github.com/hakuitachi/gov-finance-agent-skills:
1. Clone the repo (or download it) and copy SKILL.md and the skills/ folder into my skills directory
   (Claude Code: .claude/skills/gov-finance-agent-skills/ ; Codex: ~/.codex/skills/gov-finance-agent-skills/ ; Cursor: .cursor/skills/ or the project skills folder).
2. Add the Apify MCP server to my MCP configuration using the template for this client in clients/ of that repo.
   Read my Apify API token from the APIFY_TOKEN environment variable; never print it or write it into a committed file.
3. Confirm the server lists the hakuitachi Actors, then read the matching skill before calling any Actor.
```

## MCP 配置

Apify MCP Server 通过文档中的 `tools` 参数，把这五个 Actor 作为独立工具加载。工具名格式为 `{username}--{actor-name}`，例如 `hakuitachi--eu-ted-tender-change-monitor`。旧的 `actors` 参数 / `--actors` 标志仍然可用，并会合并进 `tools`。

下面使用的服务器 URL：

```text
https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor
```

### Claude Code

```bash
export APIFY_TOKEN=...   # 你的 token，保存在 shell 环境变量中
claude mcp add --transport http apify "https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor" \
  --header "Authorization: Bearer ${APIFY_TOKEN}"
```

也可以在项目中提交 `.mcp.json`（见 [clients/claude-code/mcp.json](clients/claude-code/mcp.json)）：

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

项目文件 `.cursor/mcp.json`（见 [clients/cursor/mcp.json](clients/cursor/mcp.json)）：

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

`~/.codex/config.toml`（见 [clients/codex/config.toml](clients/codex/config.toml)）：

```toml
[mcp_servers.apify]
url = "https://mcp.apify.com?tools=hakuitachi/eu-ted-tender-change-monitor,hakuitachi/sec-form-d-funding-monitor,hakuitachi/academic-literature-mcp,hakuitachi/us-federal-contracts-monitor"
bearer_token_env_var = "APIFY_TOKEN"
```

### 通用 MCP 客户端

使用带 Bearer 请求头的 Streamable HTTP，或本地 stdio：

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

更多说明见 [clients/](clients/)。支持 OAuth 的客户端可以使用不带 token 的 `https://mcp.apify.com`，并在首次连接时登录。

### 结果如何返回

通过 MCP 服务器调用 Actor 工具（或 `call-actor`）时，返回的是运行状态和存储 ID，而不是数据行。请用运行结果中的 `datasetId` 调用 `get-dataset-items` 读取数据行。`maxTotalChargeUsd` 这类运行限制应放在 `callOptions` 中，而不是放在 Actor 输入里。

## 在线示例

[`examples/`](examples/) 保存了每个技能背后记录的一小份精选样本（每个来源 5 条），来自 Actor 所用的同一批官方公开 API，并只保留机构层面的字段。可用 [`scripts/refresh_examples.py`](scripts/refresh_examples.py) 刷新或校验（仅用 Python 3 标准库，不需要密钥，也不会产生付费运行）：

```bash
python3 scripts/refresh_examples.py          # 获取新的样本
python3 scripts/refresh_examples.py --check  # 离线校验已提交的样本
```

下面这些完整示例比原始样本更进一步：

- [文献综述种子检索](examples/literature-review-search.md)：围绕一个综述问题，在 PubMed、arXiv 和 Crossref 中检索，按 DOI 和标题去重、筛选，并整理成可供文献综述矩阵使用的阅读清单。
- [由筛选清单生成的文献综述矩阵](examples/literature-review-matrix.zh-CN.md)：把筛选后的 22 篇论文转成矩阵行，附可下载的 CSV、根据标题给出的暂定主题，提取列留空。
- [来自 TED 的欧盟软件招标候选清单](examples/eu-software-tender-shortlist.md)：把一周内 CPV 722* 的合同公告清理为仍在截止期内的 IT 类公告，并按提交截止日期排序。
- [SEC Form D：来自 EDGAR 的新运营公司申报](https://github.com/hakuitachi/apify-b2b-mcp-n8n-starters/blob/main/examples/sec-form-d-operating-companies.md)：位于配套的 starters 仓库，列出最新的 Form D 和 Form D/A 申报，把集合投资基金和修订申报分开，并按已售金额排序。

## 仓库结构

```text
SKILL.md                       指向五个领域技能的路由技能
skills/<skill-name>/SKILL.md   每个 Actor 一个技能，含已核对的输入字段
clients/<client>/              各客户端的 MCP 配置模板和安装说明
examples/                      五个来源的精选在线样本和说明，以及完整示例
scripts/refresh_examples.py    刷新并校验 examples/（仅标准库，费用为 0 美元）
LICENSE                        MIT
```

## 无需自行搭建的欧盟 TED 提醒

这些技能适合按需运行查询的智能体。如果投标团队更希望每天收到现成的欧盟软件和 IT 招标邮件（CPV 722*），其中包含相关性评分、预算和截止日期，[EuroBid Radar](https://eurobid-radar.vercel.app/?utm_source=github&utm_medium=referral&utm_campaign=gov-finance-zh) 会在工作日 07:30 CET 根据官方 EU TED API v3 发送摘要。它提供 7 天免费试用，无需信用卡。

## 文献综述表格

[文献综述矩阵示例](examples/literature-review-matrix.zh-CN.md) 把种子检索中筛选出的 22 篇论文转成带空白提取列的行。如果希望直接使用这一版式，[Literature Review Matrix & Research Reading Tracker](https://draftledger.store/products/literature-review-matrix?utm_source=github&utm_medium=referral&utm_campaign=gov-finance-zh)（19 美元，一次性购买，Excel 和 Google Sheets）包含阅读清单、每篇论文一行的矩阵和主题计数。该商品目前为英文。它由 Draft & Ledger 发布，与本仓库维护者属于同一发布方。

## 无需自行搭建的 SEC Form D 融资简报

如果销售、招聘或投资团队希望每天收到现成的 SEC Form D 和 D/A 申报邮件，并把运营公司与集合投资基金分开，[FormD Pulse](https://formd-pulse-daily.vercel.app/?utm_source=github&utm_medium=referral&utm_campaign=gov-finance-zh) 会在工作日美东时间上午 7:30 根据官方 SEC EDGAR 数据发送简报。它提供 7 天免费试用，无需信用卡。

## 指南

这些技能所覆盖的各数据源的分步指南：

- EuroBid Radar 全部指南：https://eurobid-radar.vercel.app/guides/
- 欧盟 TED 软件和 IT 招标提醒（CPV 722）：https://eurobid-radar.vercel.app/guides/eu-ted-cpv-722-software-tender-alerts/
- 英国公共招标和授标（Find a Tender、Contracts Finder）：https://eurobid-radar.vercel.app/guides/uk-find-a-tender-contracts-finder-monitoring/
- 法国企业登记和 BODACC 法律事件：https://eurobid-radar.vercel.app/guides/french-company-registry-bodacc-monitoring/
- 跨 OpenAlex、PubMed 和 arXiv 的去重文献检索：https://eurobid-radar.vercel.app/guides/deduplicated-literature-search-openalex-pubmed-arxiv/
- 面向政府、金融和学术研究的 MCP 服务器与智能体技能：https://eurobid-radar.vercel.app/guides/mcp-servers-agent-skills-gov-finance-research/
- FormD Pulse 全部指南：https://formd-pulse-daily.vercel.app/guides/
- 不使用 PitchBook 跟踪 SEC Form D 申报：https://formd-pulse-daily.vercel.app/guides/track-sec-form-d-without-pitchbook/
- Form D 与 Form D/A，运营公司与基金：https://formd-pulse-daily.vercel.app/guides/form-d-vs-form-d-a-operating-companies-vs-funds/

## 相关的免费研究工具包

面向使用 Claude Code、Cursor 或 OpenAI Codex、并希望在投稿前做结构化检查的研究者，免费的 [Reviewer-Grade AI Research Agent Kit](https://autoresearch.me/research-agent-kit/) 包含 14 个 SKILL.md 流程、6 个 Python 校验脚本、4 套编辑评分标准和 8 项评估检查。同一工具包也镜像在 [hakuitachi/autoresearch-me-research-agent-kit](https://github.com/hakuitachi/autoresearch-me-research-agent-kit)。它可供个人和研究小组免费使用，无需账户。AutoResearch（https://autoresearch.me）与 karpathy/autoresearch 没有关联。

## 隐私与合规

- 所有数据来自官方公开 API 和开放数据源，不访问仅登录后可见的页面。
- Actor 会删除或隐去个人联系方式（联系人姓名、电子邮件、电话号码）；法国 Actor 还会去掉自然人和个体经营者。
- 请在各数据源的条款（例如英国开放政府许可）以及 Apify 的条款范围内使用这些数据。

## 许可证

MIT © 2026 Xiang Li (hakuitachi)。Actor 源代码不包含在本仓库中。
