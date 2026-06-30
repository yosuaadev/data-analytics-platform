"""
database/init_db.py
Membuat database SQLite + mengisi data dummy untuk Data Analytics Platform.
Jalankan: python database/init_db.py
"""

import sqlite3
import os
import random
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "analytics.db")


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # ============================================
    # Tabel: categories (kategori produk)
    # ============================================
    cur.execute("""
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    # ============================================
    # Tabel: sales (transaksi penjualan)
    # ============================================
    cur.execute("""
        CREATE TABLE sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            revenue REAL NOT NULL,
            quantity INTEGER NOT NULL,
            sale_date TEXT NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    """)

    # ============================================
    # Tabel: metrics (ringkasan KPI bisnis)
    # ============================================
    cur.execute("""
        CREATE TABLE metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric_name TEXT NOT NULL,
            metric_value TEXT NOT NULL,
            change_percent REAL NOT NULL,
            trend TEXT NOT NULL
        )
    """)

    # ============================================
    # Data: categories
    # ============================================
    categories = ["Electronics", "Fashion", "Home & Living", "Beauty", "Sports", "Books"]
    cur.executemany("INSERT INTO categories (name) VALUES (?)", [(c,) for c in categories])
    conn.commit()

    category_ids = {name: cid for cid, name in cur.execute("SELECT id, name FROM categories")}

    # ============================================
    # Data: sales (12 bulan terakhir, acak)
    # ============================================
    product_pool = {
        "Electronics": ["Smartphone X", "Wireless Earbuds", "Smartwatch Pro", "Laptop Air"],
        "Fashion": ["Denim Jacket", "Running Shoes", "Leather Bag", "Sunglasses"],
        "Home & Living": ["Aroma Diffuser", "Bedsheet Set", "LED Lamp", "Storage Box"],
        "Beauty": ["Face Serum", "Lipstick Matte", "Sunscreen SPF50", "Hair Mask"],
        "Sports": ["Yoga Mat", "Dumbbell Set", "Jersey Custom", "Water Bottle"],
        "Books": ["Novel Fiksi", "Buku Self-Improvement", "Komik Edisi Spesial", "Buku Anak"],
    }

    today = datetime.now()
    sales_rows = []
    for month_offset in range(11, -1, -1):  # 12 bulan ke belakang
        month_date = today - timedelta(days=month_offset * 30)
        for category, products in product_pool.items():
            # tiap kategori punya jumlah transaksi acak per bulan
            for _ in range(random.randint(3, 8)):
                product = random.choice(products)
                quantity = random.randint(1, 50)
                price = random.randint(50_000, 2_000_000)
                revenue = price * quantity
                day_offset = random.randint(0, 27)
                sale_date = (month_date.replace(day=1) + timedelta(days=day_offset)).strftime("%Y-%m-%d")

                sales_rows.append((
                    category_ids[category],
                    product,
                    revenue,
                    quantity,
                    sale_date
                ))

    cur.executemany("""
        INSERT INTO sales (category_id, product_name, revenue, quantity, sale_date)
        VALUES (?, ?, ?, ?, ?)
    """, sales_rows)
    conn.commit()

    # ============================================
    # Data: metrics (KPI ringkasan)
    # ============================================
    total_revenue = cur.execute("SELECT SUM(revenue) FROM sales").fetchone()[0]
    total_orders = cur.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    avg_order_value = total_revenue / total_orders if total_orders else 0
    total_units = cur.execute("SELECT SUM(quantity) FROM sales").fetchone()[0]

    metrics = [
        ("Total Revenue", f"Rp {total_revenue:,.0f}".replace(",", "."), 12.4, "up"),
        ("Total Orders", f"{total_orders:,}".replace(",", "."), 8.1, "up"),
        ("Average Order Value", f"Rp {avg_order_value:,.0f}".replace(",", "."), -2.3, "down"),
        ("Units Sold", f"{total_units:,}".replace(",", "."), 5.6, "up"),
        ("Active Categories", str(len(categories)), 0.0, "flat"),
        ("Customer Retention Rate", "76.5%", 3.2, "up"),
    ]
    cur.executemany("""
        INSERT INTO metrics (metric_name, metric_value, change_percent, trend)
        VALUES (?, ?, ?, ?)
    """, metrics)
    conn.commit()

    conn.close()
    print(f"Database berhasil dibuat di: {DB_PATH}")
    print(f"Total baris sales: {len(sales_rows)}")


if __name__ == "__main__":
    init_db()
