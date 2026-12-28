#!/usr/bin/env python3
"""Build a literature-review seed list from keyless official public APIs (PubMed, arXiv, Crossref).
Standard library only. No API keys, no Apify token, no paid Actor runs."""
import html, json, re, sys, time, urllib.parse, urllib.request, datetime
import xml.etree.ElementTree as ET

UA = "gov-finance-agent-skills-example/1.0 (mailto:xiangideal@mail.grokbot.com)"
TOPIC = "retrieval-augmented generation evaluation"

def get(url, params):
    full = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(full, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read(), full

def norm_doi(d):
    if not d:
        return None
    d = d.strip().lower()
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d)
    return d or None

def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()

records = []
log = {}
fetched_at = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()

# PubMed: phrase search in title/abstract, relevance order
st, body, url = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi", {
    "db": "pubmed", "retmode": "json", "retmax": "20", "sort": "relevance",
    "term": '"retrieval-augmented generation"[Title/Abstract] AND evaluation[Title/Abstract] AND 2023:2026[pdat]'})
es = json.loads(body)["esearchresult"]
log["pubmed"] = {"status": st, "url": url, "total": int(es["count"]), "returned": len(es["idlist"])}
time.sleep(0.5)
st, body, url2 = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi", {
    "db": "pubmed", "retmode": "json", "id": ",".join(es["idlist"])})
summ = json.loads(body)["result"]
for rank, pmid in enumerate(es["idlist"], 1):
    r = summ[pmid]
    doi = next((a["value"] for a in r.get("articleids", []) if a["idtype"] == "doi"), None)
    records.append({"source": "pubmed", "rank": rank, "title": html.unescape(r.get("title", "")).rstrip("."),
                    "year": int(r.get("pubdate", "0")[:4] or 0), "venue": r.get("source"),
                    "doi": norm_doi(doi), "id": f"PMID {pmid}",
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/", "cited_by": None,
                    "type": ", ".join(r.get("pubtype", []))})

# arXiv: phrase query, relevance order
st, body, url = get("https://export.arxiv.org/api/query", {
    "search_query": 'all:"retrieval augmented generation" AND all:evaluation',
    "sortBy": "relevance", "max_results": "20"})
root = ET.fromstring(body)
ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
entries = root.findall("a:entry", ns)
total = root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults").text
log["arxiv"] = {"status": st, "url": url, "total": int(total), "returned": len(entries)}
for rank, e in enumerate(entries, 1):
    aid = e.find("a:id", ns).text.split("/abs/")[-1]
    base = re.sub(r"v\d+$", "", aid)
    doi_el = e.find("x:doi", ns)
    jref = e.find("x:journal_ref", ns)
    records.append({"source": "arxiv", "rank": rank, "title": " ".join(e.find("a:title", ns).text.split()),
                    "year": int(e.find("a:published", ns).text[:4]),
                    "venue": (" ".join(jref.text.split()) if jref is not None else "arXiv"),
                    "doi": norm_doi(doi_el.text if doi_el is not None else None) or f"10.48550/arxiv.{base}",
                    "id": f"arXiv:{base}", "url": f"https://arxiv.org/abs/{base}", "cited_by": None,
                    "type": "preprint"})

# Crossref: title query; keep only titles that mention retrieval-augmented generation
st, body, url = get("https://api.crossref.org/works", {
    "query.title": "retrieval augmented generation evaluation", "filter": "from-pub-date:2023-01-01",
    "rows": "40", "select": "DOI,title,issued,container-title,is-referenced-by-count,type",
    "mailto": "xiangideal@mail.grokbot.com"})
msg = json.loads(body)["message"]
log["crossref"] = {"status": st, "url": url, "total": msg["total-results"], "returned": len(msg["items"])}
rank = 0
for w in msg["items"]:
    title = html.unescape((w.get("title") or [""])[0])
    nt = norm_title(title)
    if "retrieval augmented generation" not in nt:
        continue
    if w.get("type") in ("book", "book-chapter", "reference-entry", "other", "posted-content") and "evaluation" not in nt:
        continue
    if w.get("type") == "book" or w["DOI"].endswith(".fmatter"):
        continue
    rank += 1
    records.append({"source": "crossref", "rank": rank, "title": title,
                    "year": w["issued"]["date-parts"][0][0],
                    "venue": html.unescape((w.get("container-title") or [""])[0]),
                    "doi": norm_doi(w["DOI"]), "id": "doi:" + norm_doi(w["DOI"]),
                    "url": "https://doi.org/" + w["DOI"], "cited_by": w.get("is-referenced-by-count"),
                    "type": w.get("type")})

# Deduplicate: DOI first, then normalized title.
merged = []
by_doi, by_title = {}, {}
for r in records:
    key = None
    if r["doi"] and r["doi"] in by_doi:
        key = by_doi[r["doi"]]
    elif norm_title(r["title"]) in by_title:
        key = by_title[norm_title(r["title"])]
    if key is None:
        m = dict(r)
        m["sources_found"] = [r["source"]]
        m["ids"] = [r["id"]]
        merged.append(m)
        idx = len(merged) - 1
    else:
        idx = key
        m = merged[idx]
        if r["source"] not in m["sources_found"]:
            m["sources_found"].append(r["source"])
        if r["id"] not in m["ids"]:
            m["ids"].append(r["id"])
        if m["cited_by"] is None and r["cited_by"] is not None:
            m["cited_by"] = r["cited_by"]
        if (m["venue"] in (None, "", "arXiv")) and r["venue"] not in (None, "", "arXiv"):
            m["venue"] = r["venue"]
        if r["doi"] and (not m["doi"] or (m["doi"].startswith("10.48550/arxiv.") and not r["doi"].startswith("10.48550/arxiv."))):
            m["doi"] = r["doi"]
        if r["source"] == "crossref" and r["url"]:
            m["published_url"] = r["url"]
    if r["doi"]:
        by_doi.setdefault(r["doi"], idx)
    by_title.setdefault(norm_title(r["title"]), idx)

out = {"topic": TOPIC, "fetched_at_utc": fetched_at, "queries": log,
       "raw_records": len(records), "unique_records": len(merged), "records": merged}
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "seed_list.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps({"fetched_at_utc": fetched_at, "queries": {k: {kk: v[kk] for kk in ("status", "total", "returned")} for k, v in log.items()},
                  "raw": len(records), "unique": len(merged)}, indent=1))
for m in merged:
    print(f"- {m['year']} | {m['title'][:100]} | {(m['venue'] or '')[:45]} | {m['doi']} | {','.join(m['sources_found'])} | cited {m['cited_by']}")
