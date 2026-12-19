import os
import re
import requests

TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "6"))
HEADERS = {"User-Agent": "AveliaCampusHub/1.0 (mailto:dev@example.com)"}


def _normalize_doi(raw: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", raw.strip(), flags=re.I).strip()


def run(payload: dict) -> dict:
    raw = (payload.get("query") or payload.get("raw") or "").strip()
    if not raw:
        raise ValueError("Masukkan DOI atau ISBN terlebih dahulu.")

    doi = _normalize_doi(raw)
    if re.match(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$", doi):
        resp = requests.get(f"https://api.crossref.org/works/{doi}", headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        msg = resp.json().get("message", {})
        title = (msg.get("title") or ["Tanpa Judul"])[0]
        year = (
            msg.get("published", {}).get("date-parts", [[None]])[0][0]
            or msg.get("issued", {}).get("date-parts", [[None]])[0][0]
            or "n.d."
        )
        authors = []
        for a in msg.get("author", [])[:6]:
            family = a.get("family", "")
            initials = "".join(f"{p[0]}." for p in (a.get("given") or "").split() if p)
            authors.append(f"{family}, {initials}".strip(", "))
        author_str = ", ".join(authors) if authors else "Anonim"
        journal = (msg.get("container-title") or [""])[0]
        apa = f"{author_str} ({year}). {title}. {journal}. https://doi.org/{doi}".strip()
        ieee = f'{author_str}, "{title}," {journal}, {year}, doi: {doi}.'
        key = re.sub(r"\W+", "", doi)[:24] or "ref"
        bibtex = f"@article{{{key},\n  title={{{title}}},\n  journal={{{journal}}},\n  year={{{year}}}\n}}"
        return {
            "source": "crossref",
            "doi": doi,
            "title": title,
            "year": year,
            "journal": journal,
            "formats": {"apa": apa, "ieee": ieee, "bibtex": bibtex},
        }

    isbn = re.sub(r"[^0-9X]", "", raw.upper())
    if len(isbn) in (10, 13):
        resp = requests.get(
            "https://openlibrary.org/api/books",
            params={"bibkeys": f"ISBN:{isbn}", "format": "json", "jscmd": "data"},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        book = resp.json().get(f"ISBN:{isbn}")
        if not book:
            raise ValueError("ISBN tidak ditemukan di Open Library.")
        title = book.get("title", "Tanpa Judul")
        authors = ", ".join(a.get("name", "") for a in book.get("authors", [])[:4]) or "Anonim"
        year = (book.get("publish_date") or "n.d.")[-4:]
        apa = f"{authors} ({year}). {title}."
        return {"source": "openlibrary", "isbn": isbn, "title": title, "year": year, "formats": {"apa": apa}}

    raise ValueError("Gunakan DOI valid (10.xxxx/...) atau ISBN 10/13 digit.")
