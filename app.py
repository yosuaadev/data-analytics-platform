"""
app.py
Data Analytics Platform - Backend Flask
Menyediakan REST API untuk dashboard analitik (Chart.js di frontend).
"""

import os
import sqlite3
from flask import Flask, jsonify, render_template, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "analytics.db")

app = Flask(__name__)


# ============================================
# Koneksi Database (per-request, auto close)
# ============================================
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ============================================
# ROUTE: Halaman utama dashboard
# ============================================
@app.route("/")
def index():
    return render_template("index.html")


# ============================================
# API: Revenue by Product Category (Pie Chart)
# ============================================
@app.route("/api/revenue-by-category")
def revenue_by_category():
    db = get_db()
    rows = db.execute("""
        SELECT c.name AS category, SUM(s.revenue) AS total_revenue
        FROM sales s
        JOIN categories c ON s.category_id = c.id
        GROUP BY c.name
        ORDER BY total_revenue DESC
    """).fetchall()

    return jsonify({
        "labels": [row["category"] for row in rows],
        "values": [round(row["total_revenue"], 0) for row in rows]
    })


# ============================================
# API: Monthly Sales Performance (Bar Chart)
# ============================================
@app.route("/api/monthly-sales")
def monthly_sales():
    db = get_db()
    rows = db.execute("""
        SELECT strftime('%Y-%m', sale_date) AS month, SUM(revenue) AS total_revenue
        FROM sales
        GROUP BY month
        ORDER BY month ASC
    """).fetchall()

    return jsonify({
        "labels": [row["month"] for row in rows],
        "values": [round(row["total_revenue"], 0) for row in rows]
    })


# ============================================
# API: Key Business Intelligence Metrics (Tabel)
# ============================================
@app.route("/api/metrics")
def metrics():
    db = get_db()
    rows = db.execute("""
        SELECT metric_name, metric_value, change_percent, trend
        FROM metrics
    """).fetchall()

    return jsonify([
        {
            "name": row["metric_name"],
            "value": row["metric_value"],
            "change": row["change_percent"],
            "trend": row["trend"]
        }
        for row in rows
    ])


# ============================================
# API: Ringkasan gabungan (opsional, satu kali fetch)
# ============================================
@app.route("/api/summary")
def summary():
    db = get_db()

    total_revenue = db.execute("SELECT SUM(revenue) AS r FROM sales").fetchone()["r"] or 0
    total_orders = db.execute("SELECT COUNT(*) AS c FROM sales").fetchone()["c"] or 0
    total_categories = db.execute("SELECT COUNT(*) AS c FROM categories").fetchone()["c"] or 0

    return jsonify({
        "total_revenue": round(total_revenue, 0),
        "total_orders": total_orders,
        "total_categories": total_categories
    })


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        print("Database belum ditemukan. Jalankan dulu: python database/init_db.py")
    app.run(debug=True, host="0.0.0.0", port=5000)
