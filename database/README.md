# Database

Folder ini digunakan untuk menyimpan struktur database dan pengelolaan data menggunakan Supabase PostgreSQL.

## Komponen Database

1. **Fact Table** – Menyimpan data utama hasil pengolahan.
2. **Summary Tables** – Menyimpan hasil agregasi berdasarkan magnitude, depth, waktu, dan wilayah.
3. **Audit Table** – Menyimpan informasi setiap proses ETL, termasuk jumlah data dan status proses.

## Proses Database

- Membuat SQL DDL untuk struktur tabel.
- Menyimpan data hasil transformasi PySpark.
- Menggunakan UPSERT agar proses pengulangan tidak menghasilkan duplikasi data.
- Menyimpan riwayat proses ETL.

## Penanggung Jawab

Member 2 – Spark & Warehouse Engineer.
