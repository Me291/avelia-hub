from datetime import date
import json
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

DEFAULT_HOLIDAYS_2026: dict[str, str] = {
    "2026-01-01": "Tahun Baru 2026 Masehi",
    "2026-05-01": "Hari Buruh Internasional",
    "2026-06-01": "Hari Lahir Pancasila",
    "2026-08-17": "Hari Kemerdekaan RI",
    "2026-12-25": "Hari Natal",
}

HOLIDAYS_JSON_URL = (
    "https://raw.githubusercontent.com/guangrei/APIHariLibur_V2/main/holidays.json"
)
CACHE_TTL_SECONDS = 60 * 60 * 24

_CACHE: dict[str, object] = {
    "fetched_at": 0.0,
    "holidays": None,
    "source": "fallback",
}


def _normalize_date(raw: str) -> str | None:
    s = (raw or "").strip()
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        try:
            return date.fromisoformat(s).isoformat()
        except ValueError:
            return None
    if len(s) == 8 and s.isdigit():
        try:
            return date.fromisoformat(f"{s[:4]}-{s[4:6]}-{s[6:]}").isoformat()
        except ValueError:
            return None
    return None


def _fetch_remote_holidays(timeout: float = 4.0) -> dict[str, str]:
    req = Request(
        HOLIDAYS_JSON_URL,
        headers={"User-Agent": "Avelia-CampusHub/1.0"},
    )
    with urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    parsed: dict[str, str] = {}
    if isinstance(payload, dict):
        for k, v in payload.items():
            iso = _normalize_date(str(k))
            if not iso:
                continue
            if isinstance(v, dict):
                name = str(v.get("summary") or v.get("name") or v.get("description") or "Hari Libur").strip()
            else:
                name = str(v or "Hari Libur").strip()
            if name:
                parsed[iso] = name
    elif isinstance(payload, list):
        for item in payload:
            if not isinstance(item, dict):
                continue
            iso = _normalize_date(str(item.get("date") or item.get("holiday_date") or ""))
            name = str(item.get("description") or item.get("name") or "Hari Libur").strip()
            if iso and name:
                parsed[iso] = name

    if not parsed:
        raise ValueError("Respons API hari libur kosong atau tidak sesuai format.")
    return parsed


def get_holidays(force_refresh: bool = False) -> tuple[dict[str, str], str]:
    now = time.monotonic()
    cached = _CACHE.get("holidays")
    fetched_at = float(_CACHE.get("fetched_at") or 0.0)

    if not force_refresh and isinstance(cached, dict) and (now - fetched_at) < CACHE_TTL_SECONDS:
        return cached, str(_CACHE.get("source") or "cache")

    try:
        remote = _fetch_remote_holidays()
        merged = dict(DEFAULT_HOLIDAYS_2026)
        merged.update(remote)
        _CACHE["holidays"] = merged
        _CACHE["fetched_at"] = now
        _CACHE["source"] = "realtime"
        return merged, "realtime"
    except (URLError, TimeoutError, ValueError, json.JSONDecodeError, OSError):
        if isinstance(cached, dict) and cached:
            return cached, "cache_stale"
        return dict(DEFAULT_HOLIDAYS_2026), "fallback"


def check_conflicts(
    deadlines: list[str],
    holidays: dict[str, str] | None = None,
) -> list[dict]:
    holiday_map = holidays if holidays is not None else DEFAULT_HOLIDAYS_2026
    conflicts: list[dict] = []
    seen: set[str] = set()

    for raw in deadlines or []:
        iso = (raw or "").strip()
        if not iso:
            continue
        try:
            normalized = date.fromisoformat(iso).isoformat()
        except ValueError as exc:
            raise ValueError(f"Format tanggal tidak valid: '{iso}' (gunakan YYYY-MM-DD).") from exc

        if normalized in holiday_map and normalized not in seen:
            seen.add(normalized)
            conflicts.append({
                "date": normalized,
                "holiday": holiday_map[normalized],
            })

    conflicts.sort(key=lambda item: item["date"])
    return conflicts


def run(payload: dict) -> dict:
    payload = payload or {}
    deadlines = payload.get("deadlines") or []
    if not deadlines:
        raise ValueError("Daftar tanggal deadline wajib diisi.")

    force_refresh = bool(payload.get("refresh"))
    holiday_map, source = get_holidays(force_refresh=force_refresh)

    custom_holidays = payload.get("holidays")
    if isinstance(custom_holidays, dict):
        holiday_map = dict(holiday_map)
        for k, v in custom_holidays.items():
            if k and v:
                holiday_map[str(k).strip()] = str(v).strip()

    conflicts = check_conflicts(deadlines, holiday_map)
    return {
        "mode": payload.get("mode") or "overlay",
        "source": source,
        "total_checked": len(deadlines),
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
    }