#!/usr/bin/env python3
"""Shortlist recent EU software and IT contract notices (CPV 722*) from the official TED Search API v3.
Standard library only. No API key, no Apify token, no paid Actor run."""
import datetime, json, sys, urllib.request

ENDPOINT = "https://api.ted.europa.eu/v3/notices/search"
DAYS = 7
TODAY = datetime.date.today()
SINCE = TODAY - datetime.timedelta(days=DAYS)

def search(page):
    body = {
        "query": f"classification-cpv=722* AND notice-type=cn-standard AND publication-date>={SINCE:%Y%m%d}",
        "fields": ["publication-number", "notice-title", "buyer-name", "buyer-country",
                   "classification-cpv", "deadline-receipt-tender-date-lot", "estimated-value-proc",
                   "estimated-value-cur-proc", "publication-date"],
        "limit": 100, "scope": "ACTIVE", "paginationMode": "PAGE_NUMBER", "page": page,
    }
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Accept": "application/json",
                                          "User-Agent": "gov-finance-agent-skills-example/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, json.loads(r.read())

def text(v):
    if isinstance(v, dict):
        v = v.get("eng") or next(iter(v.values()), "")
    if isinstance(v, list):
        v = v[0] if v else ""
    return " ".join(str(v).split())

def english_part(title):
    # TED titles look like "Country – CPV description – Original title". Keep the original title.
    parts = [p.strip() for p in title.split(" – ")]
    return parts[-1] if len(parts) >= 3 else title

notices, page, total, status = [], 1, None, None
while True:
    status, data = search(page)
    total = data.get("totalNoticeCount")
    batch = data.get("notices", [])
    notices.extend(batch)
    if not batch or len(notices) >= (total or 0) or page >= 10:
        break
    page += 1

rows = []
for n in notices:
    cpv = sorted(set(n.get("classification-cpv") or []))
    deadlines = sorted({d[:10] for d in (n.get("deadline-receipt-tender-date-lot") or []) if d})
    future = [d for d in deadlines if d >= TODAY.isoformat()]
    countries = n.get("buyer-country") or []
    rows.append({
        "publication_number": n.get("publication-number"),
        "publication_date": (n.get("publication-date") or "")[:10],
        "ted_title_en": text(n.get("notice-title")),
        "original_title": english_part(text(n.get("notice-title"))),
        "buyer": text(n.get("buyer-name")),
        "buyer_country": countries[0] if isinstance(countries, list) and countries else text(countries),
        "cpv_722": [c for c in cpv if c.startswith("722")],
        "all_cpv": cpv,
        "it_only_cpv": all(c.startswith(("72", "48")) for c in cpv),
        "submission_deadline": future[0] if future else (deadlines[0] if deadlines else None),
        "deadline_passed": bool(deadlines) and not future,
        "estimated_value": n.get("estimated-value-proc"),
        "currency": n.get("estimated-value-cur-proc"),
        "ted_url": f"https://ted.europa.eu/en/notice/-/detail/{n.get('publication-number')}",
    })

seen, unique = set(), []
for r in rows:
    if r["publication_number"] in seen:
        continue
    seen.add(r["publication_number"])
    unique.append(r)

out = {"fetched_at_utc": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
       "http_status": status, "query_from": SINCE.isoformat(), "total_matched": total,
       "downloaded": len(notices), "unique": len(unique), "notices": unique}
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "ted_shortlist.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("fetched_at_utc", "http_status", "query_from", "total_matched", "downloaded", "unique")}))
