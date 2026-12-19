from flask import Blueprint, jsonify, render_template, request
from .routes_hub import NAV_ITEMS

keuangan_bp = Blueprint("keuangan", __name__)


@keuangan_bp.get("/patungan")
def patungan_page():
    return render_template(
        "keuangan/patungan.html",
        nav_items=NAV_ITEMS,
        active_href="/patungan",
        title="Patungan — Avelia",
    )


@keuangan_bp.post("/api/keuangan/<modul>")
def api_keuangan(modul: str):
    if modul != "patungan":
        return jsonify({"ok": False, "error": "Modul keuangan tidak dikenal."}), 404
    payload = request.get_json(silent=True) or {}
    return jsonify({"ok": True, "module": modul, "status": "shell_ready", "input": payload})
