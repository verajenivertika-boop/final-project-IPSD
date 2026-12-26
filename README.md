# Final Project IPSD

## Time-Windowed Cloud Data Platform

Proyek ini bertujuan membangun platform pengolahan data berbasis cloud dengan memanfaatkan API publik, PySpark, Supabase PostgreSQL, dan Streamlit.

## Teknologi yang Digunakan

- Python
- Google Colab
- Public REST API
- PySpark
- Supabase PostgreSQL
- Streamlit
- Plotly
- GitHub

## Alur Sistem

1. Mengambil data dari Public REST API berdasarkan rentang waktu UTC.
2. Melakukan pengolahan dan pemeriksaan kualitas data menggunakan PySpark.
3. Menyimpan data dan hasil agregasi ke Supabase PostgreSQL.
4. Menampilkan hasil pengolahan melalui dashboard Streamlit.

## Pembagian Tugas

| Anggota | Tanggung Jawab |
|---|---|
| Member 1 | API Ingestion menggunakan Google Colab |
| Member 2 | PySpark dan Supabase |
| Member 3 | Dashboard Streamlit dan deployment |
| Semua anggota | Architecture, QA, dan Reporting |

## Struktur Repository

- `ingestion/` – Pengambilan data API.
- `processing/` – Pengolahan dan quality checks.
- `database/` – SQL schema dan database.
- `dashboard/` – Aplikasi dashboard.
- `report/` – Dokumentasi dan laporan proyek.

## Project Status

Tahap persiapan repository dan pengembangan proyek.
