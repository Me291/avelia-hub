import os
import urllib.parse
import requests

TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "10"))
HEADERS = {
    "User-Agent": "AveliaCampusHub/1.0 (https://github.com/Me291; contact@example.com)",
    "Accept": "application/json",
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)

GENERIC_PREFIXES = ("daftar ", "indeks ", "templat ", "kategori ", "portal ")


def _is_generic_title(title: str | None) -> bool:
    low = (title or "").strip().lower()
    return any(low.startswith(p) for p in GENERIC_PREFIXES)


def _fetch_summary(lang: str, title: str) -> tuple[dict | None, str | None]:
    slug = urllib.parse.quote(title.strip().replace(" ", "_"), safe="")
    url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{slug}"
    resp = SESSION.get(url, timeout=TIMEOUT, allow_redirects=True)
    if resp.status_code == 404:
        return None, "not_found"
    if not resp.ok:
        return None, f"http_{resp.status_code}"

    data = resp.json()
    if data.get("type") == "disambiguation":
        return None, "disambiguation"
    extract = (data.get("extract") or "").strip()
    if not extract:
        return None, "empty_extract"

    resolved_title = data.get("title") or title
    return {
        "title": resolved_title,
        "extract": extract,
        "url": ((data.get("content_urls") or {}).get("desktop") or {}).get("page"),
    }, None


def _search_titles(lang: str, term: str) -> list[str]:
    resp = SESSION.get(
        f"https://{lang}.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "list": "search",
            "srsearch": term,
            "srnamespace": 0,
            "srlimit": 6,
            "format": "json",
        },
        timeout=TIMEOUT,
    )
    if not resp.ok:
        return []
    hits = ((resp.json().get("query") or {}).get("search")) or []
    titles = [h.get("title") for h in hits if h.get("title")]
    # Prioritaskan judul spesifik sebelum halaman "Daftar ..." / "Indeks ..."
    specific = [t for t in titles if not _is_generic_title(t)]
    generic = [t for t in titles if _is_generic_title(t)]
    return specific + generic


def _id_title_from_en(en_title: str | None) -> str | None:
    if not en_title:
        return None
    resp = SESSION.get(
        "https://en.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "titles": en_title,
            "prop": "langlinks",
            "lllang": "id",
            "format": "json",
        },
        timeout=TIMEOUT,
    )
    if not resp.ok:
        return None
    pages = ((resp.json().get("query") or {}).get("pages")) or {}
    for page in pages.values():
        links = page.get("langlinks") or []
        if links and links[0].get("*"):
            return links[0]["*"]
    return None


def _lookup_lang(lang: str, term: str) -> dict:
    last_reason = "no_match"
    try:
        item, reason = _fetch_summary(lang, term)
        if item:
            return {**item, "status": "ok", "source": "direct"}
        if reason:
            last_reason = reason

        for candidate in _search_titles(lang, term):
            item, reason = _fetch_summary(lang, candidate)
            if item:
                return {**item, "status": "ok", "source": "search"}
            if reason:
                last_reason = reason
    except requests.RequestException as exc:
        return {
            "title": None,
            "extract": None,
            "url": None,
            "status": "network_error",
            "source": None,
            "error": type(exc).__name__,
        }

    return {
        "title": None,
        "extract": None,
        "url": None,
        "status": last_reason,
        "source": None,
    }


def run(payload: dict) -> dict:
    term = (payload.get("term") or payload.get("raw") or "").strip()
    if not term:
        raise ValueError("Masukkan istilah akademik.")
    mode = payload.get("mode", "glossary")

    en_result = _lookup_lang("en", term)
    id_result = _lookup_lang("id", term)

    # Jika ID gagal atau hanya dapat halaman generik ("Daftar ..."), coba padanan langlink dari EN
    if id_result.get("status") != "ok" or _is_generic_title(id_result.get("title")):
        mapped_id_title = _id_title_from_en(en_result.get("title") or term)
        if mapped_id_title:
            try:
                mapped_item, reason = _fetch_summary("id", mapped_id_title)
                if mapped_item:
                    id_result = {**mapped_item, "status": "ok", "source": "langlink"}
                elif id_result.get("status") != "ok" and reason:
                    id_result["status"] = reason
            except requests.RequestException:
                pass

    return {
        "mode": mode,
        "term": term,
        "id": id_result,
        "en": en_result,
    }