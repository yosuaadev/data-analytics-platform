// static/js/dashboard.js
// Data Analytics Platform - Frontend Logic

const ACCENT = "#39ff8a";
const ACCENT_SOFT = "rgba(57, 255, 138, 0.25)";
const PALETTE = ["#39ff8a", "#22c1a3", "#7bf1ff", "#ffd166", "#ff8966", "#c792ff"];

let pieChartInstance = null;
let barChartInstance = null;

document.addEventListener("DOMContentLoaded", () => {
    loadAllData();

    document.getElementById("refreshBtn").addEventListener("click", (e) => {
        e.currentTarget.classList.add("spinning");
        loadAllData().finally(() => {
            setTimeout(() => e.currentTarget.classList.remove("spinning"), 600);
        });
    });
});

async function loadAllData() {
    await Promise.all([
        loadSummary(),
        loadRevenueByCategory(),
        loadMonthlySales(),
        loadMetrics()
    ]);
}

// ===================== Summary Cards =====================
async function loadSummary() {
    try {
        const res = await fetch("/api/summary");
        const data = await res.json();

        document.getElementById("sumRevenue").textContent = formatRupiah(data.total_revenue);
        document.getElementById("sumOrders").textContent = formatNumber(data.total_orders);
        document.getElementById("sumCategories").textContent = data.total_categories;
    } catch (err) {
        console.error("Gagal memuat summary:", err);
    }
}

// ===================== Pie Chart: Revenue by Category =====================
async function loadRevenueByCategory() {
    try {
        const res = await fetch("/api/revenue-by-category");
        const data = await res.json();

        const ctx = document.getElementById("categoryPieChart").getContext("2d");

        if (pieChartInstance) pieChartInstance.destroy();

        pieChartInstance = new Chart(ctx, {
            type: "doughnut",
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.values,
                    backgroundColor: PALETTE,
                    borderColor: "#0a0e0c",
                    borderWidth: 3,
                    hoverOffset: 10
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "62%",
                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            color: "#8aa399",
                            boxWidth: 10,
                            padding: 14,
                            font: { size: 11 }
                        }
                    },
                    tooltip: {
                        backgroundColor: "#111513",
                        borderColor: "#1f2924",
                        borderWidth: 1,
                        titleColor: "#e6f4ec",
                        bodyColor: "#e6f4ec",
                        callbacks: {
                            label: (ctx) => `${ctx.label}: ${formatRupiah(ctx.raw)}`
                        }
                    }
                }
            }
        });
    } catch (err) {
        console.error("Gagal memuat revenue by category:", err);
    }
}

// ===================== Bar Chart: Monthly Sales =====================
async function loadMonthlySales() {
    try {
        const res = await fetch("/api/monthly-sales");
        const data = await res.json();

        const ctx = document.getElementById("monthlyBarChart").getContext("2d");

        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, "rgba(57, 255, 138, 0.9)");
        gradient.addColorStop(1, "rgba(57, 255, 138, 0.1)");

        if (barChartInstance) barChartInstance.destroy();

        barChartInstance = new Chart(ctx, {
            type: "bar",
            data: {
                labels: data.labels,
                datasets: [{
                    label: "Revenue",
                    data: data.values,
                    backgroundColor: gradient,
                    borderRadius: 6,
                    maxBarThickness: 38
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: "#111513",
                        borderColor: "#1f2924",
                        borderWidth: 1,
                        titleColor: "#e6f4ec",
                        bodyColor: "#e6f4ec",
                        callbacks: {
                            label: (ctx) => formatRupiah(ctx.raw)
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: { color: "#8aa399", font: { size: 11 } },
                        grid: { display: false }
                    },
                    y: {
                        ticks: {
                            color: "#8aa399",
                            font: { size: 11 },
                            callback: (val) => formatCompactNumber(val)
                        },
                        grid: { color: "rgba(255,255,255,0.04)" }
                    }
                }
            }
        });
    } catch (err) {
        console.error("Gagal memuat monthly sales:", err);
    }
}

// ===================== KPI Table =====================
async function loadMetrics() {
    try {
        const res = await fetch("/api/metrics");
        const data = await res.json();

        const tbody = document.getElementById("kpiTableBody");
        tbody.innerHTML = "";

        if (!data.length) {
            tbody.innerHTML = `<tr><td colspan="4" class="loading-row">Tidak ada data metrik</td></tr>`;
            return;
        }

        data.forEach((item) => {
            const trendClass = item.trend === "up" ? "trend-up" : item.trend === "down" ? "trend-down" : "trend-flat";
            const trendIcon = item.trend === "up" ? "fa-arrow-trend-up" : item.trend === "down" ? "fa-arrow-trend-down" : "fa-minus";
            const changeSign = item.change > 0 ? "+" : "";

            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${escapeHtml(item.name)}</td>
                <td><strong>${escapeHtml(item.value)}</strong></td>
                <td>${changeSign}${item.change}%</td>
                <td><span class="trend-badge ${trendClass}"><i class="fa-solid ${trendIcon}"></i> ${item.trend.toUpperCase()}</span></td>
            `;
            tbody.appendChild(row);
        });
    } catch (err) {
        console.error("Gagal memuat metrics:", err);
    }
}

// ===================== Helpers =====================
function formatRupiah(value) {
    return "Rp " + formatNumber(value);
}

function formatNumber(value) {
    return new Intl.NumberFormat("id-ID").format(Math.round(value || 0));
}

function formatCompactNumber(value) {
    if (value >= 1_000_000_000) return (value / 1_000_000_000).toFixed(1) + "M";
    if (value >= 1_000_000) return (value / 1_000_000).toFixed(1) + "Jt";
    if (value >= 1_000) return (value / 1_000).toFixed(0) + "Rb";
    return value;
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}
