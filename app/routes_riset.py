from flask import Blueprint, jsonify, render_template, request
from services import journal_service, text_cleaner, citation_service
from .routes_hub import NAV_ITEMS

riset_bp = Blueprint("riset", __name__)


def _page(template: str, href: str, title: str):
    return render_template(template, nav_items=NAV_ITEMS, active_href=href, title=title)


@riset_bp.get("/sitasi")
def sitasi_page():
    return _page("riset/sitasi.html", "/sitasi", "Sitasi — Avelia")


@riset_bp.get("/jurnal")
def jurnal_page():
    return _page("riset/jurnal.html", "/jurnal", "Jurnal — Avelia")


@riset_bp.get("/bersih-ref")
def bersih_ref_page():
    return _page("riset/bersih_ref.html", "/bersih-ref", "Bersih Ref — Avelia")


@riset_bp.get("/konversi-bib")
def konversi_bib_page():
    return _page("riset/konversi_bib.html", "/konversi-bib", "Konversi Bib/RIS — Avelia")


@riset_bp.post("/api/riset/<modul>")
def api_riset(modul: str):
    allowed = {"sitasi", "jurnal", "bersih-ref", "konversi-bib"}
    if modul not in allowed:
        return jsonify({"ok": False, "error": "Modul riset tidak dikenal."}), 404

    payload = request.get_json(silent=True) or {}

    try:
        if modul == "jurnal":
            data = journal_service.run(payload)
            return jsonify({"ok": True, "module": modul, "data": data})

        if modul == "bersih-ref":
            data = text_cleaner.run(payload)
            return jsonify({"ok": True, "module": modul, "data": data})

        if modul == "sitasi":
            data = citation_service.run(payload)
            return jsonify({"ok": True, "module": modul, "data": data})
    except ValueError as exc:
        return jsonify({"ok": False, "module": modul, "error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"ok": False, "module": modul, "error": f"Gagal memproses {modul}: {exc}"}), 502

    return jsonify({"ok": True, "module": modul, "status": "shell_ready", "input": payload})