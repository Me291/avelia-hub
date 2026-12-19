import os
import re
import time
import requests

TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "10"))
HEADERS = {
    "User-Agent": "AveliaCampusHub/1.0 (https://github.com/Me291; local-dev)",
    "Accept": "application/json",
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)

ISSN_RE = re.compile(r"\b(\d{4}-?\d{3}[\dXx])\b")


def _get_with_retry(url: str, *, params: dict | None = None, retries: int = 2) -> requests.Response:
    last_exc = None
    for attempt in range(retries + 1):
        try:
            resp = SESSION.get(url, params=params, timeout=TIMEOUT)
            if resp.status_code in (429, 502, 503, 504) and attempt < retries:
                time.sleep(0.5 * (attempt + 1))
                continue
            return resp
        except requests.RequestException as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(0.5 * (attempt + 1))
                continue
            raise last_exc


def run(payload: dict) -> dict:
    query = ((payload or {}).get("query") or (payload or {}).get("raw") or "").strip()
    if not query:
        raise ValueError("Masukkan ISSN atau nama jurnal.")

    issn_match = ISSN_RE.search(query)
    if issn_match:
        issn = issn_match.group(1).upper()
        if "-" not in issn:
            issn = f"{issn[:4]}-{issn[4:]}"

        resp = _get_with_retry(f"https://doaj.org/api/search/journals/issn:{issn}")
        if resp.ok:
            results = (resp.json() or {}).get("results") or []
            if results:
                bib = results[0].get("bibjson") or {}
                return {
                    "source": "doaj",
                    "in_doaj": True,
                    "open_access": True,
                    "title": bib.get("title") or issn,
                    "publisher": (bib.get("publisher") or {}).get("name"),
                    "issn": issn,
                    "url": f"https://doaj.org/toc/{issn}",
                }
            return {
                "source": "doaj",
                "in_doaj": False,
                "open_access": False,
                "issn": issn,
                "title": issn,
            }

        # Fallback metadata ISSN ke Crossref jika DOAJ 502/503/504/429
        cr = _get_with_retry(f"https://api.crossref.org/journals/{issn}")
        cr_msg = ((cr.json() or {}).get("message") or {}) if cr.ok else {}
        return {
            "source": "doaj",
            "in_doaj": None,
            "open_access": None,
            "status": f"doaj_http_{resp.status_code}",
            "issn": issn,
            "title": cr_msg.get("title") or issn,
            "publisher": cr_msg.get("publisher"),
            "url": f"https://doaj.org/toc/{issn}",
            "warning": f"DOAJ sedang bermasalah (HTTP {resp.status_code}); metadata fallback dari Crossref.",
        }

    resp = _get_with_retry(
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
        params={"query": query, "format": "json", "pageSize": 5, "resultType": "core"},
    )
    resp.raise_for_status()

    rows = (((resp.json() or {}).get("resultList") or {}).get("result")) or []
    items = []
    for r in rows:
        pmid = r.get("pmid")
        pmcid = r.get("pmcid")
        url = (
            f"https://europepmc.org/article/PMC/{pmcid}" if pmcid
            else f"https://europepmc.org/article/MED/{pmid}" if pmid
            else None
        )
        items.append({
            "title": r.get("title"),
            "journal": r.get("journalTitle"),
            "year": r.get("pubYear"),
            "is_open_access": str(r.get("isOpenAccess", "")).upper() == "Y",
            "pmid": pmid,
            "url": url,
        })

    return {"source": "europepmc", "query": query, "matches": items}