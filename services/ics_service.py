from datetime import datetime, timezone
import io
import re

try:
    from .tz_utils import normalize_tz
except ImportError:
    try:
        from .tz_service import normalize_tz
    except ImportError:
        from .time_service import normalize_tz


def _escape_ics_text(value: str) -> str:
    return (
        str(value or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def _parse_dt_compact(raw: str, label: str) -> str:
    s = (raw or "").strip()
    if not s:
        raise ValueError(f"Waktu {label} wajib diisi.")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", s):
        s = f"{s}:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError as exc:
        raise ValueError(f"Format waktu {label} tidak valid: {raw}") from exc
    return dt.strftime("%Y%m%dT%H%M%S")


def build_ics_bytes(events: list[dict], tz_input: str | None = None) -> bytes:
    if not events:
        raise ValueError("Minimal satu event jadwal wajib diisi.")

    default_code, default_iana, _ = normalize_tz(tz_input)
    dtstamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Avelia//CampusHub//ID",
        "CALSCALE:GREGORIAN",
    ]

    for i, ev in enumerate(events):
        ev = ev or {}
        title = (ev.get("title") or "Kuliah").strip() or "Kuliah"
        start = _parse_dt_compact(ev.get("start") or "", f"mulai event #{i + 1}")
        end = _parse_dt_compact(ev.get("end") or "", f"selesai event #{i + 1}")
        if end <= start:
            raise ValueError(f"Jam selesai harus lebih besar dari jam mulai pada '{title}'.")

        ev_code, ev_iana, _ = normalize_tz(ev.get("tz") or default_code)
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:avelia-{i}-{start}@local",
            f"DTSTAMP:{dtstamp}",
            f"DTSTART;TZID={ev_iana}:{start}",
            f"DTEND;TZID={ev_iana}:{end}",
            f"SUMMARY:{_escape_ics_text(f'{title} ({ev_code})')}",
            "END:VEVENT",
        ])

    lines.append("END:VCALENDAR")
    buf = io.BytesIO(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    return buf.getvalue()


def run(payload: dict) -> dict:
    payload = payload or {}
    events = payload.get("events") or []
    tz_code, iana, _ = normalize_tz(payload.get("tz"))
    ics_text = build_ics_bytes(events, tz_code).decode("utf-8")
    return {
        "tz": tz_code,
        "iana": iana,
        "event_count": len(events),
        "ics": ics_text,
    }