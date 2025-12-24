# Projek Produk

Aplikasi Flask sederhana untuk memfilter produk dari file Excel dan menampilkan hasilnya di browser.

## Prasyarat

- Python 3.9+ (disarankan)
- Paket Python:
  - Flask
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
pip install flask pandas openpyxl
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

## Catatan

- Filter menggunakan kolom `Sale Price`, `Rating`, `Reviews`, dan `Brand`.
- Jika nama kolom di Excel berbeda, sesuaikan di `app.py`.
