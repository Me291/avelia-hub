from datetime import date, datetime
from zoneinfo import ZoneInfo

TZ_MAP = {
    "WIB": ("Asia/Jakarta", "UTC+7"),
    "WITA": ("Asia/Makassar", "UTC+8"),
    "WIT": ("Asia/Jayapura", "UTC+9"),
}

IANA_TO_CODE = {
    "Asia/Jakarta": "WIB",
    "Asia/Pontianak": "WIB",
    "Asia/Makassar": "WITA",
    "Asia/Jayapura": "WIT",
}


def normalize_tz(tz_input: str | None) -> tuple[str, str, ZoneInfo]:
    raw = (tz_input or "").strip().upper()
    if raw in TZ_MAP:
        iana, _ = TZ_MAP[raw]
        return raw, iana, ZoneInfo(iana)

    raw_orig = (tz_input or "").strip()
    if raw_orig in IANA_TO_CODE:
        code = IANA_TO_CODE[raw_orig]
        return code, raw_orig, ZoneInfo(raw_orig)

    return "WIB", "Asia/Jakarta", ZoneInfo("Asia/Jakarta")


def now_in_tz(tz_input: str | None = None) -> dict:
    code, iana, zone = normalize_tz(tz_input)
    dt = datetime.now(zone)
    return {
        "code": code,
        "iana": iana,
        "iso": dt.isoformat(),
        "formatted": dt.strftime("%d %b %Y %H:%M"),
    }


def countdown_in_tz(
    target_date_str: str,
    tz_input: str | None = None,
    sessions_per_day: int = 4,
) -> dict:
    raw = (target_date_str or "").strip()
    if not raw:
        raise ValueError("Tanggal target wajib diisi (YYYY-MM-DD).")

    try:
        target = date.fromisoformat(raw)
    except ValueError as exc:
        raise ValueError("Format target_date harus YYYY-MM-DD.") from exc

    code, iana, zone = normalize_tz(tz_input)
    now_dt = datetime.now(zone)
    days_left = (target - now_dt.date()).days

    try:
        per_day = int(sessions_per_day if sessions_per_day is not None else 4)
    except (TypeError, ValueError):
        per_day = 4
    per_day = max(1, min(per_day, 16))

    return {
        "tz": code,
        "iana": iana,
        "target_date": target.isoformat(),
        "days_left": days_left,
        "suggested_pomodoro_sessions": max(0, days_left * per_day),
        "now": now_dt.strftime(f"%d %b %Y %H:%M:%S {code}"),
        "iso": now_dt.isoformat(),
    }
