from flask import Blueprint, render_template

hub_bp = Blueprint("hub", __name__)

NAV_ITEMS = [
    {"href": "/", "label": "Hub", "group": "hub", "desc": "Ringkasan utilitas & riwayat lokal"},
    {"href": "/sitasi", "label": "Sitasi", "group": "riset", "desc": "DOI/ISBN ke APA, IEEE, BibTeX"},
    {"href": "/jurnal", "label": "Jurnal", "group": "riset", "desc": "Cek indeks & open-access"},
    {"href": "/bersih-ref", "label": "Bersih Ref", "group": "riset", "desc": "Rapikan teks referensi PDF"},
    {"href": "/konversi-bib", "label": "Bib/RIS", "group": "riset", "desc": "Konversi batch sitasi in-memory"},
    {"href": "/nilai", "label": "Nilai & IPK", "group": "waktu", "desc": "Simulasi IPK & nilai minimal UAS"},
    {"href": "/jadwal-ics", "label": "Jadwal .ics", "group": "waktu", "desc": "Export jadwal kuliah ke kalender"},
    {"href": "/hitung-mundur", "label": "Countdown", "group": "waktu", "desc": "Hitung mundur UTS/UAS/sidang"},
    {"href": "/kalender-kampus", "label": "Kalender", "group": "waktu", "desc": "Overlay libur & tenggat tugas"},
    {"href": "/glosarium", "label": "Glosarium", "group": "istilah", "desc": "Istilah lintas jurusan"},
    {"href": "/padanan", "label": "Padanan", "group": "istilah", "desc": "Padanan istilah ID-EN"},
    {"href": "/presentasi", "label": "Presentasi", "group": "istilah", "desc": "Estimasi durasi slide & naskah"},
    {"href": "/patungan", "label": "Patungan", "group": "keuangan", "desc": "Bagi biaya & konversi kurs"},
]


@hub_bp.get("/")
def index():
    return render_template(
        "hub.html",
        nav_items=NAV_ITEMS,
        active_href="/",
        title="Avelia — Hub",
    )
