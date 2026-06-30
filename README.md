# Data Analytics Platform (Flask + SQLite + Chart.js)

Dashboard business intelligence dengan tema dark + neon green, backend Flask yang menyediakan REST API, dan visualisasi data interaktif menggunakan Chart.js.

## Struktur Folder

```
data-analytics-platform/
├── app.py                     # Backend Flask + API endpoints
├── requirements.txt           # Dependency Python
├── database/
│   ├── init_db.py             # Script pembuatan & seeding database SQLite
│   └── analytics.db           # Dibuat otomatis setelah menjalankan init_db.py
├── templates/
│   └── index.html             # Halaman dashboard (Jinja2 template)
└── static/
    ├── css/
    │   └── style.css          # Dark theme + neon green accent
    └── js/
        └── dashboard.js       # Fetch API & render Chart.js
```

## Cara Instalasi

1. **Buat virtual environment (opsional tapi disarankan)**
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/Mac
   venv\Scripts\activate      # Windows
   ```

2. **Install dependency**
   ```bash
   pip install -r requirements.txt
   ```

3. **Inisialisasi database**
   Script ini akan membuat `database/analytics.db` (SQLite) beserta data dummy 12 bulan transaksi untuk 6 kategori produk:
   ```bash
   python database/init_db.py
   ```

4. **Jalankan server Flask**
   ```bash
   python app.py
   ```

5. **Buka dashboard**
   Akses `http://localhost:5000` di browser.

## API Endpoints

| Endpoint                       | Method | Deskripsi                                              |
|--------------------------------|--------|---------------------------------------------------------|
| `/api/summary`                 | GET    | Ringkasan total revenue, total orders, total kategori   |
| `/api/revenue-by-category`     | GET    | Data untuk pie chart (revenue per kategori produk)      |
| `/api/monthly-sales`           | GET    | Data untuk bar chart (penjualan per bulan)              |
| `/api/metrics`                 | GET    | Key Business Intelligence Metrics untuk tabel ringkasan |

Semua endpoint mengembalikan JSON dan diambil langsung dari database SQLite menggunakan query SQL (bukan data statis).

## Fitur Dashboard

- **Pie/Doughnut Chart** — Revenue by Product Category, dengan tooltip format Rupiah.
- **Bar Chart** — Monthly Sales Performance dengan gradient hijau neon dan sumbu Y yang diformat ringkas (Rb/Jt/M).
- **Tabel KPI** — Key Business Intelligence Metrics (Total Revenue, Orders, AOV, Units Sold, dll) lengkap dengan badge tren naik/turun/stabil.
- **Tombol Refresh** — Menarik ulang seluruh data dari API secara real-time tanpa reload halaman.
- **Dark Theme Neon Green** — Desain futuristik dengan efek glow pada aksen warna hijau neon (`#39ff8a`).

## Mengganti ke Database Lain (MySQL/PostgreSQL)

Project ini memakai SQLite agar mudah dijalankan tanpa setup server database. Jika ingin pindah ke MySQL/PostgreSQL:

1. Install driver yang sesuai, contoh untuk MySQL: `pip install mysql-connector-python` atau gunakan SQLAlchemy.
2. Ganti fungsi `get_db()` di `app.py` agar membuka koneksi ke server database, bukan file SQLite.
3. Sesuaikan sedikit sintaks query SQL jika diperlukan (misalnya fungsi `strftime` di SQLite berbeda dengan `DATE_FORMAT` di MySQL).

## Pengembangan Selanjutnya

- Tambahkan filter rentang tanggal pada dashboard (hari ini, minggu ini, bulan ini, custom range).
- Tambahkan autentikasi (login) sebelum mengakses dashboard dan API.
- Cache hasil query di endpoint API jika data sangat besar (misalnya dengan Flask-Caching).
- Export data tabel KPI ke PDF/Excel.
