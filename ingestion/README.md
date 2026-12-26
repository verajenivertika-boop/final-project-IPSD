# Data Ingestion

Folder ini digunakan untuk proses pengambilan data dari Public REST API menggunakan Python dan Google Colab.

## Proses Ingestion

1. Mengambil data berdasarkan rentang waktu UTC (starttime dan endtime).
2. Melakukan pagination atau pembagian data berdasarkan subwindow jika diperlukan.
3. Menangani HTTP timeout dan API rate limits.
4. Melakukan normalisasi tipe data dari JSON.
5. Menyiapkan data mentah untuk diproses menggunakan PySpark.

## Output

- Notebook Google Colab (`.ipynb`)
- Data hasil ekstraksi API
- Dokumentasi skema data

## Penanggung Jawab

Member 1 – Ingestion Engineer.
