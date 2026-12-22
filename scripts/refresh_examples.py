#!/usr/bin/env python3
"""Refresh the curated sample outputs in examples/.

Python 3 standard library only. Reads keyless official public APIs, costs $0,
and never calls paid Apify Actors. Every record is rebuilt from an allow-list of
fields (the same field names the matching hakuitachi Actor uses), so contact
details, natural persons, street addresses and judgment free text are never
copied into the samples.

Usage (from the repository root):
    python3 scripts/refresh_examples.py            # refresh all five samples
    python3 scripts/refresh_examples.py --only eu-ted-tenders uk-tenders
    python3 scripts/refresh_examples.py --check    # validate existing files only
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
PER_SOURCE = 5
TIMEOUT = 40
# SEC asks automated clients to declare themselves with contact information.
# The declared UA the SEC Form D Actor uses; SEC rejects undeclared automated clients with 403.
SEC_USER_AGENT = "SecFormDFundingMonitor/1.0 (Apify Actor; contact: support@apify.com)"
USER_AGENT = "gov-finance-agent-skills/examples (+https://github.com/hakuitachi/gov-finance-agent-skills)"


# --------------------------------------------------------------------------- HTTP
def _request(url: str, *, data: dict | None = None, sec: bool = False, retries: int = 3) -> bytes:
    headers = {"User-Agent": SEC_USER_AGENT if sec else USER_AGENT, "Accept": "*/*"}
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last = exc
            status = getattr(exc, "code", None)
            if status is not None and status < 500 and status != 429:
                break
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed for {urllib.parse.urlsplit(url).netloc}: {last}")


def get_json(url: str, **kw) -> dict:
    return json.loads(_request(url, **kw).decode("utf-8"))


def post_json(url: str, payload: dict) -> dict:
    return json.loads(_request(url, data=payload).decode("utf-8"))


# --------------------------------------------------------------------------- cleaning
EMAIL_RE = re.compile(r"[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}", re.I)
PHONE_RE = re.compile(r"(?<![\w/.\-])(?:\+\d[\d\s().\-]{6,}\d|00\d{1,3}[\s().\-]+[\d\s().\-]{5,}\d)(?!\w)")


def clean(value: object, limit: int = 400) -> str | None:
    if value is None:
        return None
    text = html.unescape(str(value))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = EMAIL_RE.sub("", text)
    text = PHONE_RE.sub("", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] or None


def fold(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def number(value: object) -> float | int | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return value
    try:
        num = float(str(value).replace(" ", "").replace(",", "."))
    except ValueError:
        return None
    return int(num) if num.is_integer() else num


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# --------------------------------------------------------------------------- EU TED
TED_URL = "https://api.ted.europa.eu/v3/notices/search"
TED_FIELDS = [
    "publication-number", "notice-title", "buyer-name", "organisation-name-buyer",
    "buyer-country", "classification-cpv", "notice-type", "publication-date",
    "deadline-receipt-request", "estimated-value-proc", "estimated-value-cur-proc",
    "estimated-value-lot", "estimated-value-cur-lot",
]
TED_COUNTRY_LANG = {
    "AUT": "deu", "BEL": "nld", "BGR": "bul", "HRV": "hrv", "CZE": "ces", "DNK": "dan",
    "EST": "est", "FIN": "fin", "FRA": "fra", "DEU": "deu", "GRC": "ell", "HUN": "hun",
    "IRL": "eng", "ITA": "ita", "LVA": "lav", "LTU": "lit", "LUX": "fra", "NLD": "nld",
    "POL": "pol", "PRT": "por", "ROU": "ron", "SVK": "slk", "SVN": "slv", "ESP": "spa",
    "SWE": "swe", "GBR": "eng",
}
STREET_RE = re.compile(
    r"\b(rue|avenue|av\.|boulevard|bd|street|road|strasse|stra\u00dfe|str\.|calle|via|ulica|ul\.|"
    r"esplanade|all[ée]e|chemin|route|platz|square|lane|drive)\b",
    re.I,
)


def _ted_text(value: object, prefs: list[str]) -> str | None:
    if isinstance(value, str):
        return clean(value)
    if isinstance(value, list):
        return clean(value[0]) if value else None
    if isinstance(value, dict):
        for lang in prefs + sorted(value):
            if lang and value.get(lang):
                return _ted_text(value[lang], prefs)
    return None


def _ted_first(value: object) -> object:
    if isinstance(value, list):
        return value[0] if value else None
    return value


def fetch_eu_ted() -> list[dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y%m%d")
    payload = {
        "query": f"publication-date>={since} AND notice-type=cn-standard SORT BY publication-date DESC",
        "fields": TED_FIELDS,
        "limit": 100,
        "scope": "ALL",
        "paginationMode": "ITERATION",
    }
    notices = post_json(TED_URL, payload).get("notices") or []
    out: list[dict] = []
    seen_buyers: set[str] = set()
    for n in notices:
        pub = str(n.get("publication-number") or "").strip()
        if not re.fullmatch(r"\d{1,8}-\d{4}", pub):
            continue
        country = _ted_first(n.get("buyer-country"))
        country = str(country).strip().upper() if country else None
        lang = TED_COUNTRY_LANG.get(country or "", "")
        title = _ted_text(n.get("notice-title"), ["eng", lang, "fra", "deu"])
        buyer = _ted_text(n.get("buyer-name") or n.get("organisation-name-buyer"), [lang, "eng", "fra", "deu"])
        if not title or not buyer or buyer in seen_buyers:
            continue
        if STREET_RE.search(title):
            continue  # skip titles that mention a street address
        value = number(_ted_first(n.get("estimated-value-proc")))
        currency = _ted_first(n.get("estimated-value-cur-proc"))
        if value is None:
            lots = n.get("estimated-value-lot")
            if isinstance(lots, list) and lots:
                nums = [x for x in (number(v) for v in lots) if x is not None]
                value = sum(nums) if nums else None
                currency = _ted_first(n.get("estimated-value-cur-lot"))
        deadline = _ted_first(n.get("deadline-receipt-request"))
        cpv: list[str] = []
        for code in n.get("classification-cpv") or []:
            if str(code) not in cpv:
                cpv.append(str(code))
        seen_buyers.add(buyer)
        out.append({
            "record_type": "notice",
            "publication_number": pub,
            "title": title,
            "buyer_name": buyer,
            "buyer_country": country,
            "cpv_codes": cpv,
            "notice_type": clean(n.get("notice-type")),
            "publication_date": str(n.get("publication-date") or "")[:10] or None,
            "submission_deadline": str(deadline) if deadline else None,
            "estimated_value": value,
            "currency": str(currency) if currency else None,
            "ted_notice_url": f"https://ted.europa.eu/en/notice/-/detail/{pub}",
        })
        if len(out) >= PER_SOURCE:
            break
    return out


# --------------------------------------------------------------------------- UK tenders
UK_FTS_URL = "https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages?limit=100"


def _uk_cpv(node: object, found: list[str]) -> None:
    if isinstance(node, dict):
        for key in ("classification", "additionalClassifications"):
            items = node.get(key)
            items = items if isinstance(items, list) else [items]
            for item in items:
                if isinstance(item, dict) and str(item.get("scheme", "")).upper() == "CPV":
                    cid = str(item.get("id") or "")
                    if cid and cid not in found:
                        found.append(cid)
        for v in node.values():
            _uk_cpv(v, found)
    elif isinstance(node, list):
        for v in node:
            _uk_cpv(v, found)


def _uk_money(*nodes: object) -> tuple[float | int | None, str | None]:
    for node in nodes:
        if isinstance(node, dict):
            amount = number(node.get("amount"))
            if amount is None:
                amount = number(node.get("amountGross"))
            if amount is not None:
                return amount, node.get("currency")
    return None, None


def fetch_uk_tenders() -> list[dict]:
    releases = get_json(UK_FTS_URL).get("releases") or []
    out: list[dict] = []
    seen: set[str] = set()
    for r in releases:
        ocid = r.get("ocid")
        tender = r.get("tender") or {}
        if not ocid or ocid in seen:
            continue
        buyer = (r.get("buyer") or {}).get("name")
        if not buyer:
            for p in r.get("parties") or []:
                if "buyer" in (p.get("roles") or []):
                    buyer = p.get("name")
                    break
        title = clean(tender.get("title"))
        if not title or not buyer:
            continue
        tags = [str(t) for t in (r.get("tag") or [])]
        awards = [a for a in (r.get("awards") or []) if isinstance(a, dict)]
        amount, currency = _uk_money(tender.get("value"), tender.get("minValue"))
        if amount is None and awards:
            amount, currency = _uk_money(*(a.get("value") for a in awards))
        award_date = next((str(a["date"]) for a in awards if a.get("date")), None)
        suppliers: list[str] = []
        for a in awards:
            for s in a.get("suppliers") or []:
                name = clean(s.get("name")) if isinstance(s, dict) else None
                if name and name not in suppliers:
                    suppliers.append(name)
        cpv: list[str] = []
        _uk_cpv(r, cpv)
        release_id = str(r.get("id") or "")
        seen.add(ocid)
        out.append({
            "source": "fts",
            "ocid": ocid,
            "releaseId": release_id or None,
            "releaseDate": r.get("date"),
            "tags": tags,
            "changeType": "award" if "award" in tags else "new",
            "title": title,
            "buyerName": clean(buyer),
            "cpvCodes": cpv,
            "valueAmount": amount,
            "currency": currency,
            "tenderStatus": tender.get("status"),
            "deadline": (tender.get("tenderPeriod") or {}).get("endDate"),
            "awardDate": award_date,
            "suppliers": suppliers,
            "noticeUrl": f"https://www.find-tender.service.gov.uk/Notice/{release_id}" if release_id else None,
        })
        if len(out) >= PER_SOURCE:
            break
    return out


# --------------------------------------------------------------------------- SEC Form D
SEC_LATEST = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=D&owner=include&count=100&output=atom"
ATOM = {"a": "http://www.w3.org/2005/Atom"}
ENTITY_SUFFIX_RE = re.compile(
    r"\b(inc|llc|l\.l\.c|lp|l\.p|ltd|limited|corp|corporation|company|co|fund|partners|holdings|"
    r"trust|plc|gmbh|s\.a|sa|ag|bv|llp|capital|ventures|series|group|investments)\b\.?",
    re.I,
)


def _xml_text(node: ET.Element | None, path: str) -> str | None:
    if node is None:
        return None
    found = node.find(path)
    if found is None or found.text is None:
        return None
    return found.text.strip() or None


def fetch_sec_form_d() -> list[dict]:
    feed = ET.fromstring(_request(SEC_LATEST, sec=True))
    entries = []
    for e in feed.findall("a:entry", ATOM):
        cat = e.find("a:category", ATOM)
        form_type = cat.get("term") if cat is not None else None
        if form_type not in {"D", "D/A"}:
            continue
        summary = html.unescape(e.findtext("a:summary", default="", namespaces=ATOM))
        filed = re.search(r"Filed:</b>\s*(\d{4}-\d{2}-\d{2})", summary)
        link = e.find("a:link", ATOM)
        href = link.get("href") if link is not None else ""
        m = re.search(r"/edgar/data/(\d+)/(\d+)/([\d\-]+)-index", href or "")
        if not m or not filed:
            continue
        entries.append((form_type, filed.group(1), m.group(1), m.group(2), m.group(3)))

    out: list[dict] = []
    amendments = 0
    originals = 0
    for form_type, filed, cik, folder, accession in entries:
        # keep a mix: at most one amendment, rest original Form D
        if form_type == "D/A" and amendments >= 1:
            continue
        if form_type == "D" and originals >= PER_SOURCE - 1:
            continue
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{folder}/primary_doc.xml"
        time.sleep(0.3)  # stay well under SEC's 10 requests/second limit
        try:
            doc = ET.fromstring(_request(url, sec=True))
        except ET.ParseError:
            continue
        issuer = doc.find("primaryIssuer")
        name = clean(_xml_text(issuer, "entityName"))
        entity_type = _xml_text(issuer, "entityType")
        if not name or not ENTITY_SUFFIX_RE.search(name):
            continue  # keep only clearly named legal entities
        offering = doc.find("offeringData")
        industry = offering.find("industryGroup") if offering is not None else None
        industry_group = _xml_text(industry, "industryGroupType")
        fund_type = _xml_text(industry, "investmentFundInfo/investmentFundType")
        if industry_group and fund_type:
            industry_group = f"{industry_group}: {fund_type}"
        exemptions = []
        if offering is not None:
            exemptions = [x.text.strip() for x in offering.findall("federalExemptionsExclusions/item") if x.text and x.text.strip()]
        year = _xml_text(issuer, "yearOfInc/value")
        amounts = offering.find("offeringSalesAmounts") if offering is not None else None

        def amt(tag: str):
            raw = _xml_text(amounts, tag)
            return number(raw) if raw and raw.lower() != "indefinite" else None

        investors = number(_xml_text(offering, "investors/totalNumberAlreadyInvested"))
        out.append({
            "accessionNumber": accession,
            "cik": str(int(_xml_text(issuer, "cik") or cik)),
            "issuerName": name,
            "formType": form_type,
            "isAmendment": form_type == "D/A",
            "previousAccession": _xml_text(offering, "typeOfFiling/newOrAmendment/previousAccessionNumber"),
            "filingDate": filed,
            "jurisdiction": _xml_text(issuer, "jurisdictionOfInc"),
            "entityType": entity_type,
            "yearOfInc": int(year) if year and year.isdigit() else None,
            "industryGroup": industry_group,
            "isPooledFund": (industry_group or "").lower().startswith("pooled investment fund"),
            "city": clean(_xml_text(issuer, "issuerAddress/city")),
            "state": _xml_text(issuer, "issuerAddress/stateOrCountry"),
            "dateOfFirstSale": _xml_text(offering, "typeOfFiling/dateOfFirstSale/value"),
            "totalOfferingAmount": amt("totalOfferingAmount"),
            "totalAmountSold": amt("totalAmountSold"),
            "totalRemaining": amt("totalRemaining"),
            "minimumInvestment": number(_xml_text(offering, "minimumInvestmentAccepted")),
            "totalInvestors": int(investors) if investors is not None else None,
            "federalExemptions": exemptions,
            "filingUrl": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{folder}/{accession}-index.html",
            "changeType": "amendment" if form_type == "D/A" else "new",
        })
        if form_type == "D/A":
            amendments += 1
        else:
            originals += 1
        if len(out) >= PER_SOURCE:
            break
    out.sort(key=lambda x: (x["filingDate"], x["formType"] == "D"), reverse=True)
    return out


# --------------------------------------------------------------------------- France BODACC
BODACC_URL = "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/records"
COMPANY_SEARCH_URL = "https://recherche-entreprises.api.gouv.fr/search"
SOLE_TRADER_FORMS = (
    "entrepreneur individuel", "personne physique", "commercant", "artisan",
    "agent commercial", "profession liberale", "exploitant agricole",
)


def _json_field(value: object) -> object:
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    return value


def _persons(payload: object) -> list[dict]:
    if isinstance(payload, dict):
        if "personne" in payload:
            return _persons(payload["personne"])
        return [payload]
    if isinstance(payload, list):
        out: list[dict] = []
        for item in payload:
            out.extend(_persons(item))
        return out
    return []


def _is_natural(person: dict) -> bool:
    kind = str(person.get("typePersonne") or "").strip().lower()
    if kind in {"pp", "personne_physique", "physique"}:
        return True
    if person.get("prenom"):
        return True
    if person.get("nom") and not person.get("denomination"):
        return True
    if kind not in {"pm", "personne_morale", "morale"} and not person.get("denomination"):
        return True
    return False


def _event_type(family: str, jugement: object, acte: object) -> str | None:
    if family == "creation":
        return "creation"
    if family == "immatriculation":
        text = fold(json.dumps(acte, ensure_ascii=False)) if acte else ""
        if "personne physique" in text:
            return None
        if "vente" in text or "achat" in text:
            return "sale"
        if "creation" in text:
            return "creation"
        return "modification"
    if family == "modification":
        return "modification"
    if family == "vente":
        return "sale"
    if family == "radiation":
        return "radiation"
    if family in {"dpc", "cbc"}:
        return "accounts_filing"
    if family in {"collective", "conciliation"}:
        text = fold(json.dumps(jugement, ensure_ascii=False)) if jugement else ""
        if "liquidation" in text:
            return "liquidation"
        if "ouverture" in text:
            return "insolvency_opening"
        return "insolvency_judgment"
    return None


def _restricted(siren: str) -> bool:
    """Mirror the Actor: drop companies that opted out of commercial diffusion."""
    time.sleep(0.25)
    try:
        data = get_json(f"{COMPANY_SEARCH_URL}?q={urllib.parse.quote(siren)}")
    except RuntimeError:
        return True  # cannot verify -> do not include
    for r in data.get("results") or []:
        if str(r.get("siren")) != siren:
            continue
        if r.get("opposition_diffusion_commerciale") is True:
            return True
        codes = [r.get("statut_diffusion"), (r.get("siege") or {}).get("statut_diffusion_etablissement")]
        if any(str(c or "").strip().upper() in {"P", "N"} for c in codes):
            return True
        nature = "".join(ch for ch in str(r.get("nature_juridique") or "") if ch.isdigit())
        return nature == "1000"
    return True  # not found -> do not include


def fetch_france() -> list[dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=10)).strftime("%Y-%m-%d")
    records: list[dict] = []
    for family_group in ("'collective'", "'creation','immatriculation'", "'modification'", "'vente','radiation'"):
        params = {
            "limit": "60",
            "order_by": "dateparution desc",
            "where": f"dateparution >= date'{since}' AND familleavis in ({family_group})",
            "select": "id,dateparution,familleavis,numerodepartement,registre,listepersonnes,jugement,acte,cp,ville",
        }
        records.extend(get_json(f"{BODACC_URL}?{urllib.parse.urlencode(params)}").get("results") or [])
    records.sort(key=lambda r: str(r.get("dateparution") or ""), reverse=True)
    out: list[dict] = []
    per_type: dict[str, int] = {}
    seen: set[str] = set()
    for rec in records:
        family = str(rec.get("familleavis") or "").lower()
        persons = _persons(_json_field(rec.get("listepersonnes")))
        if not persons or any(_is_natural(p) for p in persons):
            continue
        company = next((p for p in persons if p.get("denomination")), None)
        if not company:
            continue
        legal_form = clean(company.get("formeJuridique"))
        if legal_form and any(tok in fold(legal_form) for tok in SOLE_TRADER_FORMS):
            continue
        registre = rec.get("registre") or []
        siren = re.sub(r"\D", "", str(registre[0])) if registre else ""
        if len(siren) != 9:
            immat = company.get("numeroImmatriculation")
            if isinstance(immat, dict):
                siren = re.sub(r"\D", "", str(immat.get("numeroIdentification") or ""))
        if len(siren) != 9 or siren in seen:
            continue
        acte = _json_field(rec.get("acte"))
        if "personne physique" in fold(json.dumps(acte, ensure_ascii=False) if acte else ""):
            continue
        event_type = _event_type(family, _json_field(rec.get("jugement")), acte)
        if not event_type or per_type.get(event_type, 0) >= 1:
            continue
        name = clean(company.get("denomination"))
        if not name or "[ND]" in name.upper() or "PROTEG" in fold(name).upper():
            continue
        if _restricted(siren):
            continue
        siege = company.get("adresseSiegeSocial") if isinstance(company.get("adresseSiegeSocial"), dict) else {}
        postcode = clean(rec.get("cp")) or clean(siege.get("codePostal"))
        city = clean(rec.get("ville")) or clean(siege.get("ville"))
        if postcode and not re.fullmatch(r"\d{5}", postcode):
            postcode = None
        per_type[event_type] = per_type.get(event_type, 0) + 1
        seen.add(siren)
        out.append({
            "eventId": rec.get("id"),
            "source": "bodacc",
            "eventType": event_type,
            "publicationDate": rec.get("dateparution"),
            "department": clean(rec.get("numerodepartement")),
            "siren": siren,
            "companyName": name,
            "legalForm": legal_form,
            "postcode": postcode,
            "city": city,
        })
        if len(out) >= PER_SOURCE:
            break
    return out


# --------------------------------------------------------------------------- Academic (OpenAlex)
OPENALEX_URL = "https://api.openalex.org/works"
ACADEMIC_QUERY = "bearing fault diagnosis"


def fetch_academic() -> list[dict]:
    now = datetime.now(timezone.utc)
    params = {
        "filter": (
            f"title_and_abstract.search:{ACADEMIC_QUERY},"
            f"from_publication_date:{(now - timedelta(days=120)).strftime('%Y-%m-%d')},"
            f"to_publication_date:{now.strftime('%Y-%m-%d')},type:article|preprint"
        ),
        "sort": "cited_by_count:desc",
        "per-page": "25",
    }
    works = get_json(f"{OPENALEX_URL}?{urllib.parse.urlencode(params)}").get("results") or []
    out: list[dict] = []
    for w in works:
        title = clean(w.get("title") or w.get("display_name"))
        if not title:
            continue
        doi = w.get("doi")
        doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi) if doi else None
        location = w.get("primary_location") or {}
        source = location.get("source") or {}
        arxiv_id = None
        for cand in (doi or "", (w.get("ids") or {}).get("arxiv") or "", location.get("landing_page_url") or ""):
            m = re.search(r"arxiv[./:](\d{4}\.\d{4,5})(v\d+)?", str(cand), re.I)
            if m:
                arxiv_id = m.group(1)
                break
        out.append({
            "title": title,
            "year": w.get("publication_year"),
            "publication_date": w.get("publication_date"),
            "doi": doi,
            "arxiv_id": arxiv_id,
            "openalex_id": str(w.get("id") or "").rsplit("/", 1)[-1] or None,
            "venue": clean(source.get("display_name")),
            "work_type": w.get("type"),
            "citation_count": w.get("cited_by_count"),
            "open_access": (w.get("open_access") or {}).get("is_oa"),
            "topic": clean((w.get("primary_topic") or {}).get("display_name")),
            "sources_found": ["openalex"],
        })
        if len(out) >= PER_SOURCE:
            break
    return out


# --------------------------------------------------------------------------- validation
SOURCES = {
    "eu-ted-tenders": {
        "fetch": fetch_eu_ted,
        "required": ["record_type", "publication_number", "title", "buyer_name", "buyer_country", "publication_date"],
        "actor": "hakuitachi/eu-ted-tender-change-monitor",
        "skill": "skills/eu-ted-tender-monitor/SKILL.md",
        "source_name": "EU TED Search API v3",
        "source_url": "https://docs.ted.europa.eu/api/index.html",
        "shows": "Recent EU contract notices (notice type cn-standard) from distinct buyers, using the English title when TED provides one.",
    },
    "uk-tenders": {
        "fetch": fetch_uk_tenders,
        "required": ["source", "ocid", "title", "buyerName", "releaseDate"],
        "actor": "hakuitachi/uk-tenders-change-monitor",
        "skill": "skills/uk-tenders-monitor/SKILL.md",
        "source_name": "UK Find a Tender OCDS API",
        "source_url": "https://www.find-tender.service.gov.uk/apidocumentation",
        "shows": "The latest Find a Tender releases, with tender or award stage, value, deadline or award date, and winning supplier organisations.",
    },
    "sec-form-d": {
        "fetch": fetch_sec_form_d,
        "required": ["accessionNumber", "cik", "issuerName", "formType", "filingDate"],
        "actor": "hakuitachi/sec-form-d-funding-monitor",
        "skill": "skills/sec-form-d-funding/SKILL.md",
        "source_name": "SEC EDGAR latest Form D filings and primary_doc.xml",
        "source_url": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=D",
        "shows": "Recent Form D and Form D/A filings at issuer (company) level. Related-person names, addresses and phone numbers in the filing are never copied.",
    },
    "france-company-events": {
        "fetch": fetch_france,
        "required": ["siren", "companyName", "eventType", "publicationDate"],
        "actor": "hakuitachi/france-company-events-monitor",
        "skill": "skills/france-company-events/SKILL.md",
        "source_name": "BODACC open data, OpenDataSoft API v2.1",
        "source_url": "https://bodacc-datadila.opendatasoft.com/explore/dataset/annonces-commerciales/",
        "shows": "Recent BODACC announcements about legal entities only. Natural persons, sole traders, companies that restricted diffusion, street addresses and judgment free text are dropped.",
    },
    "academic-literature": {
        "fetch": fetch_academic,
        "required": ["title", "year", "citation_count"],
        "actor": "hakuitachi/academic-literature-mcp",
        "skill": "skills/academic-literature-search/SKILL.md",
        "source_name": "OpenAlex Works API (keyless)",
        "source_url": "https://docs.openalex.org/",
        "shows": f'Recent, most-cited works matching "{ACADEMIC_QUERY}" published in the last 120 days. Author names are omitted.',
    },
}

FORBIDDEN_KEY_RE = re.compile(
    r"(e-?mail|phone|telephone|fax|contact|person(?!nel)|director|officer|related|street|address|adresse|"
    r"administration|prenom|birth|firstname|lastname|token|secret|password|api_?key|author|jugement|complement)",
    re.I,
)
SECRET_RE = re.compile(
    r"(apify_api_[A-Za-z0-9]+|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|Bearer\s+[A-Za-z0-9._\-]{10,})"
)
STREET_VALUE_RE = re.compile(
    r"\b\d{1,5}[a-z]?,?\s+(?:[\w'.\-]+\s+){0,3}?(?:street|st\.|road|rd\.|avenue|ave\.|boulevard|blvd|lane|drive|rue|all[ée]e|chemin|impasse)\b"
    r"|\b(?:rue|avenue|boulevard|all[ée]e|impasse|chemin|esplanade)\s+(?:de\s+|du\s+|des\s+|la\s+|le\s+)?[A-Z\u00c0-\u00dd]",
    re.I,
)


def _walk(value: object, path: str = ""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield path + "/" + str(k), k, v
            yield from _walk(v, path + "/" + str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from _walk(v, f"{path}[{i}]")


def validate(name: str, items: object) -> list[str]:
    problems: list[str] = []
    if not isinstance(items, list):
        return [f"{name}: root is not an array"]
    if not 3 <= len(items) <= 5:
        problems.append(f"{name}: expected 3-5 items, got {len(items)}")
    required = SOURCES[name]["required"]
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            problems.append(f"{name}[{i}]: not an object")
            continue
        for key in required:
            if item.get(key) in (None, "", []):
                problems.append(f"{name}[{i}]: missing {key}")
    for path, key, value in _walk(items):
        if FORBIDDEN_KEY_RE.search(str(key)):
            problems.append(f"{name}{path}: forbidden field name")
        if isinstance(value, str):
            if EMAIL_RE.search(value):
                problems.append(f"{name}{path}: email address")
            if PHONE_RE.search(value):
                problems.append(f"{name}{path}: phone number")
            if SECRET_RE.search(value):
                problems.append(f"{name}{path}: token-like string")
            if STREET_VALUE_RE.search(value):
                problems.append(f"{name}{path}: possible street address: {value[:80]}")
    if name == "france-company-events":
        allowed = {"eventId", "source", "eventType", "publicationDate", "department", "siren",
                   "companyName", "legalForm", "postcode", "city"}
        for i, item in enumerate(items):
            if isinstance(item, dict) and set(item) - allowed:
                problems.append(f"{name}[{i}]: unexpected fields {sorted(set(item) - allowed)}")
    return problems


ROW_RE = re.compile(r"\[([\w\-]+)\.json\]\([^)]*\) \|.*\| \d+ \| ([\dTZ:\-]+|n/a) \|")


def write_readme(refreshed: dict[str, str]) -> None:
    lines = [
        "# Live examples",
        "",
        "Small, curated samples that show the kind of records each Actor behind these skills returns.",
        "They are refreshed by [scripts/refresh_examples.py](../scripts/refresh_examples.py), which reads the same",
        "**official, keyless public APIs** the Actors use, keeps only an allow-list of fields, and costs nothing to run.",
        "The samples are illustrative: the Actors add monitoring, change detection, deduplication and stricter",
        "privacy filtering on top of these raw public records.",
        "",
        "| File | Actor | Official public source | Items | Refreshed (UTC) |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, meta in SOURCES.items():
        path = EXAMPLES / f"{name}.json"
        count = len(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else 0
        actor_name = meta["actor"].split("/")[1]
        lines.append(
            f"| [{name}.json]({name}.json) | [{actor_name}](https://apify.com/{meta['actor']}) "
            f"| [{meta['source_name']}]({meta['source_url']}) | {count} | {refreshed.get(name, 'n/a')} |"
        )
    lines += ["", "## What each sample shows", ""]
    for name, meta in SOURCES.items():
        lines.append(f"- **{name}.json**: {meta['shows']} Skill: [{meta['skill']}](../{meta['skill']}).")
    lines += [
        "",
        "## Refresh the samples",
        "",
        "```bash",
        "python3 scripts/refresh_examples.py          # fetch fresh samples and rewrite this folder",
        "python3 scripts/refresh_examples.py --check  # validate the committed files only (no network)",
        "```",
        "",
        "Python 3.9+ standard library only; no API keys, no Apify token and no paid runs are needed.",
        "",
        "## Get fresh data through an agent",
        "",
        "Connect the Apify MCP Server as described in the [root README](../README.md#mcp-configuration), then ask your agent, for example:",
        "",
        "```text",
        "Use the eu-ted-tender-monitor skill to list EU contract notices published in the last 3 days for CPV 72200000.",
        "```",
        "",
        "Actor runs are pay-per-event and billed to the Apify account that authenticates the MCP connection.",
        "",
        "## Privacy",
        "",
        "Samples contain organisation-level public records only: no contact persons, emails, phone numbers, street",
        "addresses, directors or authors. French samples keep legal entities only and drop natural persons, sole",
        "traders and companies that restricted diffusion of their registry data.",
        "",
    ]
    (EXAMPLES / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", nargs="+", choices=sorted(SOURCES), help="refresh only these samples")
    parser.add_argument("--check", action="store_true", help="validate existing files without network access")
    args = parser.parse_args()
    EXAMPLES.mkdir(exist_ok=True)

    refreshed: dict[str, str] = {}
    readme = EXAMPLES / "README.md"
    if readme.exists():
        for m in ROW_RE.finditer(readme.read_text(encoding="utf-8")):
            refreshed[m.group(1)] = m.group(2)

    failures: list[str] = []
    if not args.check:
        stamp = now_utc()
        for name in args.only or list(SOURCES):
            try:
                items = SOURCES[name]["fetch"]()
            except Exception as exc:  # keep the previous file on failure
                failures.append(f"{name}: fetch failed: {exc}")
                continue
            problems = validate(name, items)
            if problems:
                failures.extend(problems)
                continue
            (EXAMPLES / f"{name}.json").write_text(
                json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            refreshed[name] = stamp
            print(f"{name}: wrote {len(items)} items")

    for name in SOURCES:
        path = EXAMPLES / f"{name}.json"
        if not path.exists():
            failures.append(f"{name}: file missing")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            failures.append(f"{name}: invalid JSON: {exc}")
            continue
        failures.extend(validate(name, data))

    if not failures:
        write_readme(refreshed)
    if failures:
        print("FAILED:", file=sys.stderr)
        for f in failures:
            print("  " + f, file=sys.stderr)
        return 1
    print("validation: all samples valid, zero PII findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
