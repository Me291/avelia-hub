# Avelia (`avelia-hub`)

Aplikasi web Flask modular untuk kebutuhan waktu dan akademik mahasiswa, dirancang *stateless* agar nyaman dijalankan secara lokal maupun di-deploy ke Vercel. Antarmuka modul **Waktu** memakai sistem desain **Blue Ocean** dengan *fallback* lokal agar tetap responsif saat endpoint belum aktif atau jaringan sedang bermasalah.

## Fitur Utama (Modul Waktu)

| Modul | Route | Endpoint API | Service Backend | Ringkasan Fungsi |
| :--- | :--- | :--- | :--- | :--- |
| **Countdown** | `/hitung-mundur` | `POST /api/waktu/hitung-mundur` | `services/time_service.py` | Hitung sisa hari ke target akademik, zona waktu (`WIB`/`WITA`/`WIT`), dan estimasi sesi Pomodoro. |
| **Jadwal `.ics`** | `/jadwal-ics` | `POST /api/waktu/jadwal-ics` | `services/ics_service.py` | Generator `VCALENDAR` in-memory dengan *escaping* RFC 5545, *download* berkas, dan salin teks. |
| **Kalender Kampus** | `/kalender-kampus` | `POST /api/waktu/kalender-kampus` | `services/calendar_service.py` | Cek bentrok *deadline* dengan hari libur (fetch *realtime* + cache TTL + *fallback* lokal). |
| **Nilai & IPK** | `/nilai` | `POST /api/waktu/nilai` | `services/grade_service.py` | Proyeksi IPS dari daftar SKS & bobot serta kalkulasi nilai minimal UAS untuk mencapai target. |

## Struktur Proyek

```text
Avelia/
├── api/
│   └── index.py                 # Entry point aplikasi Flask (kompatibel Vercel)
├── routes/
│   ├── routes_hub.py            # Navigasi utama (NAV_ITEMS) & hub
│   └── routes_waktu.py          # Blueprint modul Waktu + error handling terpusat
├── services/
│   ├── time_service.py          # Logika hitung mundur & helper zona waktu (zoneinfo)
│   ├── tz_utils.py              # Utilitas normalisasi WIB/WITA/WIT (opsional/kompatibel)
│   ├── ics_service.py           # Penyusun & validator event .ics
│   ├── calendar_service.py      # Overlay kalender, cache TTL, & fallback
│   └── grade_service.py         # Perhitungan IPS & target nilai UAS
├── templates/
│   ├── base.html
│   └── waktu/
│       ├── hitung_mundur.html
│       ├── jadwal_ics.html
│       ├── kalender_kampus.html
│       └── nilai.html
└── requirements.txt
