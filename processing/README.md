# Data Processing

Folder ini digunakan untuk proses pengolahan dan transformasi data menggunakan PySpark.

## Proses Pengolahan Data

1. Membuat Spark DataFrame dengan skema data yang ditentukan.
2. Melakukan data quality checks untuk memisahkan data valid dan tidak valid.
3. Menyimpan data tidak valid ke proses quarantine beserta alasan penolakannya.
4. Melakukan feature engineering seperti magnitude tier, depth zone, dan informasi waktu UTC.
5. Melakukan agregasi data berdasarkan waktu, wilayah, magnitude, dan depth.
6. Menyiapkan hasil pengolahan untuk disimpan ke Supabase PostgreSQL.

## Output

- PySpark processing code.
- Data hasil transformasi.
- Data valid dan rejected.
- Hasil agregasi.

## Penanggung Jawab

Member 2 – Spark & Warehouse Engineer.
