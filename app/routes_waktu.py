from flask import Blueprint, jsonify, render_template, request
from services import ics_service, time_service
from .routes_hub import NAV_ITEMS

try:
    from services.tz_utils import normalize_tz
except ImportError:
    normalize_tz = time_service.normalize_tz

try:
    from services import calendar_service
except ImportError:
    calendar_service = None

try:
    from services import grade_service
except ImportError:
    grade_service = None

waktu_bp = Blueprint("waktu", __name__)


def _page(template: str, href: str, title: str):
    return render_template(template, nav_items=NAV_ITEMS, active_href=href, title=title)


def _run_module(modul: str, tz_code: str, fn, error_prefix: str):
    try:
        data = fn()
        return jsonify({"ok": True, "module": modul, "tz": tz_code, "data": data})
    except ValueError as exc:
        return jsonify({"ok": False, "module": modul, "tz": tz_code, "error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"ok": False, "module": modul, "tz": tz_code, "error": f"{error_prefix}: {exc}"}), 500


@waktu_bp.get("/nilai")
def nilai_page():
    return _page("waktu/nilai.html", "/nilai", "Nilai & IPK — Avelia")


@waktu_bp.get("/jadwal-ics")
def jadwal_ics_page():
    return _page("waktu/jadwal_ics.html", "/jadwal-ics", "Jadwal .ics — Avelia")


@waktu_bp.get("/hitung-mundur")
def hitung_mundur_page():
    return _page("waktu/hitung_mundur.html", "/hitung-mundur", "Countdown — Avelia")


@waktu_bp.get("/kalender-kampus")
def kalender_kampus_page():
    return _page("waktu/kalender_kampus.html", "/kalender-kampus", "Kalender Kampus — Avelia")


@waktu_bp.post("/api/waktu/<modul>")
def api_waktu(modul: str):
    allowed = {"nilai", "jadwal-ics", "hitung-mundur", "kalender-kampus"}
    if modul not in allowed:
        return jsonify({"ok": False, "error": "Modul waktu tidak dikenal."}), 404

    payload = request.get_json(silent=True) or {}
    tz_code, iana, _ = normalize_tz(payload.get("tz"))
    payload_with_tz = {**payload, "tz": tz_code}

    if modul == "hitung-mundur":
        return _run_module(modul, tz_code, lambda: time_service.run(payload_with_tz), "Gagal menghitung waktu")

    if modul == "jadwal-ics":
        return _run_module(modul, tz_code, lambda: ics_service.run(payload_with_tz), "Gagal membuat .ics")

    if modul == "kalender-kampus" and calendar_service is not None:
        return _run_module(modul, tz_code, lambda: calendar_service.run(payload_with_tz), "Gagal memeriksa kalender")

    if modul == "nilai" and grade_service is not None:
        return _run_module(modul, tz_code, lambda: grade_service.run(payload_with_tz), "Gagal menghitung nilai")

    return jsonify({
        "ok": True,
        "module": modul,
        "tz": tz_code,
        "iana": iana,
        "status": "shell_ready",
        "input": payload_with_tz,
    })