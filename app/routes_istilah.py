from flask import Blueprint, jsonify, render_template, request
from services import glossary_service
from .routes_hub import NAV_ITEMS

istilah_bp = Blueprint("istilah", __name__)


def _page(template: str, href: str, title: str):
    return render_template(template, nav_items=NAV_ITEMS, active_href=href, title=title)


@istilah_bp.get("/glosarium")
def glosarium_page():
    return _page("istilah/glosarium.html", "/glosarium", "Glosarium — Avelia")


@istilah_bp.get("/padanan")
def padanan_page():
    return _page("istilah/padanan.html", "/padanan", "Padanan — Avelia")


@istilah_bp.get("/presentasi")
def presentasi_page():
    return _page("istilah/presentasi.html", "/presentasi", "Presentasi — Avelia")


@istilah_bp.post("/api/istilah/<modul>")
def api_istilah(modul: str):
    allowed = {"glosarium", "padanan", "presentasi"}
    if modul not in allowed:
        return jsonify({"ok": False, "error": "Modul istilah tidak dikenal."}), 404

    payload = request.get_json(silent=True) or {}

    if modul in {"glosarium", "padanan"}:
        try:
            service_payload = {**payload, "mode": "pair" if modul == "padanan" else "glossary"}
            data = glossary_service.run(service_payload)
            return jsonify({"ok": True, "module": modul, "data": data})
        except ValueError as exc:
            return jsonify({"ok": False, "module": modul, "error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"ok": False, "module": modul, "error": f"Gagal memuat {modul}: {exc}"}), 502

    return jsonify({"ok": True, "module": modul, "status": "shell_ready", "input": payload})