# Projek Produk

Dashboard Flask untuk clustering produk dengan K-Means dan menampilkan segmentasi harga (murah, sepadan, mahal) dari file Excel.

## Prasyarat

- Python 3.9+ (disarankan)
- Paket Python:
  - Flask
  - numpy
  - pandas
  - openpyxl

## Instalasi

```bash
python -m venv .venv
```

Windows (PowerShell):
```powershell
.venv\Scripts\Activate.ps1
```

Mac/Linux:
```bash
source .venv/bin/activate
```

Instal dependensi:
```bash
pip install flask numpy pandas openpyxl
```

## Menjalankan

Pastikan file `datakami.xlsx` ada di root project, lalu jalankan:

```bash
python app.py
```

Akses di browser:

```
http://127.0.0.1:5000
```

## Fitur Utama

- Clustering K-Means berdasarkan `Sale Price`, `Rating`, `Reviews`.
- Label segmen otomatis: murah, sepadan, mahal (berdasarkan rata-rata harga cluster).
- Dashboard ringkasan + filter brand/segmen.
- Cek segmen produk baru via modal (tanpa menambah data ke dataset).

## Cara Kerja

### Alur Proses Data
1) Aplikasi membaca `datakami.xlsx` saat request masuk.
2) Kolom yang dipakai: `Product Name`, `Sale Price`, `Rating`, `Reviews`, `Brand`.
3) `Sale Price`, `Rating`, `Reviews` dibersihkan dan diubah ke numerik; baris kosong dibuang.
4) Fitur numerik distandardisasi (mean=0, std=1) agar skala setara.
5) K-Means dijalankan dengan K=3 sampai centroid stabil.
6) Tiap cluster dihitung rata-rata harga, lalu diberi label:
   - harga terendah = murah
   - harga tengah = sepadan
   - harga tertinggi = mahal
7) Dashboard merangkum statistik dan menampilkan produk tersegmentasi.

### Alur Filter di Dashboard
1) User memilih Brand dan Segmen di form filter.
2) Aplikasi membaca query `?brand=...&cluster=...`.
3) Data hasil clustering difilter sesuai pilihan.
4) Hasil ditampilkan (maksimal 24 produk termurah).

### Alur Cek Segmen Produk Baru
1) User klik tombol **Cek Segmen Produk Baru**.
2) Modal muncul dan user mengisi harga, rating, review.
3) Data input distandardisasi dengan mean/std dari dataset.
4) Jarak ke tiap centroid dihitung, lalu diambil yang terdekat.
5) Sistem menampilkan label segmen + jarak ke centroid (tanpa menyimpan ke data).

## Langkah Penggunaan (Step by Step)

1) Pastikan `datakami.xlsx` tersedia di root project.
2) Jalankan aplikasi: `python app.py`.
3) Buka `http://127.0.0.1:5000`.
4) Lihat ringkasan cluster dan daftar produk.
5) Gunakan filter Brand/Segmen jika ingin fokus analisis.
6) Klik **Cek Segmen Produk Baru** untuk uji produk baru.

## Struktur Data

File `datakami.xlsx` minimal punya kolom berikut:

- `Product Name`
- `Sale Price`
- `Rating`
- `Reviews`
- `Brand`

Jika nama kolom berbeda, sesuaikan di `app.py`.
