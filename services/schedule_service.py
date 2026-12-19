from datetime import date, datetime
from .tz_service import normalize_tz

DEFAULT_HOLIDAYS_2026 = {
    "2026-01-01": "Tahun Baru Masehi",
    "2026-03-20": "Hari Raya Idulfitri (perkiraan)",
    "2026-05-01": "Hari Buruh Internasional",
    "2026-08-17": "Hari Kemerdekaan RI",
    "2026-12-25": "Hari Natal",
}


def run(payload: dict) -> dict:
    mode = payload.get("mode", "countdown")
    tz_code, iana, zone = normalize_tz(payload.get("tz"))
    now = datetime.now(zone)

    if mode == "overlay":
        deadlines = payload.get("deadlines") or []
        conflicts = [
            {"date": d, "holiday": DEFAULT_HOLIDAYS_2026[d]}
            for d in deadlines
            if d in DEFAULT_HOLIDAYS_2026
        ]
        return {"tz": tz_code, "iana": iana, "conflicts": conflicts, "holidays": DEFAULT_HOLIDAYS_2026}

    target_str = payload.get("target_date") or date.today().isoformat()
    target_dt = datetime.fromisoformat(target_str).replace(tzinfo=zone)
    diff_days = (target_dt.date() - now.date()).days
    sessions = max(1, diff_days * 2)
    return {
        "tz": tz_code,
        "iana": iana,
        "now": now.strftime("%Y-%m-%d %H:%M"),
        "days_left": diff_days,
        "suggested_pomodoro_sessions": sessions,
    }
