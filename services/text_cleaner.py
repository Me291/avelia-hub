import re


def clean_reference_text(raw: str) -> str:
    text = raw.replace("\r\n", "\n")
    text = re.sub(r"-\s*\n\s*", "", text)
    text = re.sub(r"\s*\n\s*", " ", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def convert_bibtex_entries(raw: str) -> list[dict]:
    entries = []
    for block in re.findall(r"@(\w+)\s*\{([^@]+)\}", raw):
        etype, body = block[0].lower(), block[1]
        parts = body.split(",", 1)
        key = parts[0].strip()
        title_m = re.search(r"title\s*=\s*[\{\"](.+?)[\}\"]", body, re.S | re.I)
        year_m = re.search(r"year\s*=\s*[\{\"']?(\d{4})", body, re.I)
        title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else key
        year = year_m.group(1) if year_m else "n.d."
        entries.append({"type": etype, "key": key, "title": title, "year": year, "apa": f"{key} ({year}). {title}."})
    return entries


def run(payload: dict) -> dict:
    mode = payload.get("mode", "clean")
    raw = payload.get("text") or payload.get("raw") or ""
    if mode == "convert":
        return {"mode": "convert", "entries": convert_bibtex_entries(raw)}
    return {"mode": "clean", "cleaned": clean_reference_text(raw)}
