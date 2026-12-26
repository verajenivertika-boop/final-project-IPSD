# Final Project IPSD

## Time-Windowed Cloud Data Platform

Proyek ini bertujuan membangun platform pengolahan data berbasis cloud dengan memanfaatkan Public REST API, PySpark, Supabase PostgreSQL, dan Streamlit.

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
3. Memisahkan data valid dan tidak valid (quarantine).
4. Menyimpan data dan hasil agregasi ke Supabase PostgreSQL.
5. Menampilkan hasil pengolahan melalui dashboard Streamlit.

## Project Requirements

- Menggunakan parameter waktu UTC (`starttime` dan `endtime`).
- Mendukung pagination atau pembagian data menjadi subwindow.
- Menangani HTTP timeout dan API rate limits.
- Melakukan validasi kualitas data.
- Menyimpan audit untuk setiap proses ETL.
- Menggunakan UPSERT untuk mencegah duplikasi data.
- Menyediakan dashboard interaktif dengan berbagai filter.

## Pembagian Tugas

| Anggota | Tanggung Jawab |
|---|---|
| Member 1 | API Ingestion menggunakan Google Colab |
| Member 2 | PySpark dan Supabase PostgreSQL |
| Member 3 | Dashboard Streamlit dan Cloud Deployment |
| Semua anggota | Architecture, QA, dan Reporting |

## Struktur Repository

- `ingestion/` – Pengambilan data dari API.
- `processing/` – Pengolahan data dan quality checks.
- `database/` – SQL schema dan pengelolaan database.
- `dashboard/` – Aplikasi visualisasi menggunakan Streamlit.
- `report/` – Dokumentasi dan laporan proyek.

## Team Contribution

Seluruh anggota kelompok berkontribusi dalam perancangan arsitektur, pengujian kualitas data, evaluasi sistem, dan penyusunan laporan akhir.

## Project Status

- [x] Repository structure created.
- [x] API ingestion using USGS Earthquake API.
- [x] UTC time-window extraction and pagination.
- [x] Data normalization and quality validation.
- [x] Valid and rejected data exported to CSV.
- [ ] PySpark data processing.
- [ ] Supabase PostgreSQL integration.
- [ ] Streamlit dashboard development.
- [ ] Cloud deployment and final testing.

Project development is in progress. Each team member is responsible for completing their assigned components.
