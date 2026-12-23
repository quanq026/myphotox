"""Generate supporting charts for the MyPhotoX report and slide deck.

Run: python docs/generate_charts.py
Outputs to docs/assets/*.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.edgecolor": "#cbd5e1",
    "axes.labelcolor": "#0f172a",
    "text.color": "#0f172a",
    "xtick.color": "#475569",
    "ytick.color": "#334155",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

NAVY = "#0f2742"
BLUE = "#2563eb"
TEAL = "#0e7490"
GREEN = "#059669"
AMBER = "#d97706"
SLATE = "#64748b"
LIGHT = "#f1f5f9"
BORDER = "#cbd5e1"


def save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved {path}")


# 1) Cost breakdown -----------------------------------------------------------
def cost_chart():
    items = [
        ("VM Standard_B2als_v2 (730h)", 38.40, BLUE),
        ("Public IP Standard Static (730h)", 3.65, TEAL),
        ("OS disk 30 GB Standard SSD (E4)", 2.40, AMBER),
        ("PostgreSQL 16 local (container)", 0.0, GREEN),
        ("Monitoring stack (Prometheus/Grafana/Loki)", 0.0, GREEN),
        ("DNS sslip.io + TLS Let's Encrypt", 0.0, GREEN),
    ]
    labels = [i[0] for i in items][::-1]
    vals = [i[1] for i in items][::-1]
    colors = [i[2] for i in items][::-1]

    fig, ax = plt.subplots(figsize=(10, 4.8))
    bars = ax.barh(labels, vals, color=colors, height=0.55, zorder=3)
    for b, v in zip(bars, vals):
        if v > 0:
            ax.text(v + 0.6, b.get_y() + b.get_height() / 2, f"${v:,.2f}", va="center", fontsize=10.5, fontweight="bold", color=NAVY)
        else:
            ax.text(0.5, b.get_y() + b.get_height() / 2, "$0.00 (dùng chung VM)", va="center", fontsize=9.5, color=SLATE)

    ax.set_xlim(0, 46)
    ax.set_xlabel("USD / tháng (ước tính, chưa gồm VAT & băng thông vượt mức)")
    ax.set_title("Ước tính chi phí hạ tầng Azure — MyPhotoX (East Asia, 730 giờ/tháng)", fontsize=13.5, fontweight="bold", color=NAVY, loc="left", pad=14)
    ax.grid(axis="x", color="#e2e8f0", zorder=0)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)

    ax.text(45.5, 4.55, "Tổng ≈ $44,45/tháng", ha="right", va="top", fontsize=12.5, fontweight="bold", color=GREEN,
            bbox=dict(boxstyle="round,pad=0.45", fc="#ecfdf5", ec="#a7f3d0"))
    ax.text(45.5, 3.85, "Tiết kiệm ~$25,68/tháng so với Azure Managed PostgreSQL", ha="right", va="top", fontsize=9.2, color=SLATE)
    save(fig, "cost-breakdown.png")


# 2) Load test summary --------------------------------------------------------
def loadtest_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.55, 1]})
    labels = ["avg", "median", "p90", "p95", "max"]
    vals = [1.81, 1.16, 2.67, 5.43, 16.57]
    cols = [BLUE, BLUE, BLUE, GREEN, AMBER]
    bars = ax1.bar(labels, vals, color=cols, width=0.58, zorder=3)
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.45, f"{v:.2f} ms", ha="center", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_ylim(0, 19.5)
    ax1.set_ylabel("Thời gian phản hồi (ms)")
    ax1.set_title("Phân bố latency HTTP (810 request, 30 VUs, 40 s)", fontsize=12, fontweight="bold", color=NAVY, loc="left")
    ax1.grid(axis="y", color="#e2e8f0", zorder=0)
    for s in ["top", "right"]:
        ax1.spines[s].set_visible(False)
    ax1.text(0.02, 0.95, "Ngưỡng p95 < 500 ms\nThực tế: 5,43 ms", transform=ax1.transAxes, ha="left", va="top", fontsize=9.3, color=GREEN,
             bbox=dict(boxstyle="round,pad=0.4", fc="#ecfdf5", ec="#a7f3d0"))

    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.add_patch(FancyBboxPatch((0.4, 0.8), 9.2, 8.4, boxstyle="round,pad=0.15,rounding_size=0.4", fc="#f8fafc", ec=BORDER, lw=1.3))
    ax2.text(5, 8.2, "Độ tin cậy & thông lượng", ha="center", fontsize=12, fontweight="bold", color=NAVY)
    ax2.text(5, 6.55, "810 / 810", ha="center", fontsize=30, fontweight="bold", color=GREEN)
    ax2.text(5, 5.55, "check đạt (100%)", ha="center", fontsize=10.5, color=SLATE)
    ax2.plot([1.2, 8.8], [4.65, 4.65], color="#e2e8f0", lw=1.2)
    ax2.text(5, 3.65, "0,00% lỗi HTTP", ha="center", fontsize=15, fontweight="bold", color=NAVY)
    ax2.text(5, 2.55, "810 request  •  19,9 req/s", ha="center", fontsize=10.2, color=SLATE)
    ax2.text(5, 1.65, "603 iterations  •  0 VU bị interrupt", ha="center", fontsize=9.5, color=SLATE)
    fig.suptitle("Kết quả k6 load test — MyPhotoX production", x=0.02, ha="left", fontsize=14, fontweight="bold", color=NAVY)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "loadtest-summary.png")


# 3) Idle resource usage ------------------------------------------------------
def monitoring_chart():
    fig, ax = plt.subplots(figsize=(10, 2.9))
    rows = [
        ("CPU node (trung bình quanh load test, max 7,61%)", 3.98, f"3,98%  (min 2,19% / max 7,61%)", BLUE),
        ("RAM sử dụng (4 GB VM, còn ~2,9 GB available)", 26.16, "26,16%", TEAL),
        ("Disk / (29 GB, đã dùng 6,6 GB)", 24.0, "24%  (6,6 GB / 29 GB)", AMBER),
    ]
    for idx, (label, val, text, col) in enumerate(rows):
        y = len(rows) - idx
        ax.barh([y], [100], color="#e2e8f0", height=0.44, zorder=1)
        ax.barh([y], [val], color=col, height=0.44, zorder=2)
        ax.text(-1.5, y, label, ha="right", va="center", fontsize=10.3, color=NAVY, fontweight="bold")
        ax.text(val + 1.4, y, text, ha="left", va="center", fontsize=10, color=SLATE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0.2, 3.8)
    ax.axis("off")
    ax.set_title("Mức sử dụng tài nguyên VM khi idle / sau load test (Prometheus)", fontsize=13, fontweight="bold", color=NAVY, loc="left", pad=8)
    save(fig, "monitoring-idle.png")


# 4) CI/CD pipeline -----------------------------------------------------------
def pipeline_chart():
    fig, ax = plt.subplots(figsize=(14, 3.7))
    ax.set_xlim(0, 138)
    ax.set_ylim(0, 37)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    stages = [
        ("1. Frontend CI", "25 s", ["npm install", "security:scan-xss", "Vite build + precompress"], "#dbeafe", BLUE),
        ("2. Backend CI", "344 s", ["go mod verify", "go vet + go build", "go test: config / form / register"], "#dcfce7", GREEN),
        ("3. Docker CD (GHCR)", "344 s", ["multi-stage build", "push :latest / :sha-*", "push :v1.0 khi tag"], "#ede9fe", "#7c3aed"),
        ("4. Deploy Azure VM", "53 s", ["azure/login@v2", "az vm run-command", "pull + recreate + /health"], "#fef3c7", AMBER),
    ]
    w, h, gap, x0, y0 = 29.5, 22, 5.0, 2, 6
    for i, (title, dur, lines, bg, ec) in enumerate(stages):
        x = x0 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle="round,pad=0.25,rounding_size=1.0", fc=bg, ec=ec, lw=1.6))
        ax.text(x + 1.5, y0 + h - 2.2, title, fontsize=9.8, fontweight="bold", color=NAVY, va="top")
        ax.text(x + w - 1.4, y0 + h - 2.2, dur, fontsize=9.2, fontweight="bold", color=ec, va="top", ha="right")
        ax.text(x + 1.5, y0 + h - 6.2, "\n".join(lines), fontsize=8.4, color="#334155", va="top", linespacing=1.5)
        if i < len(stages) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.35, y0 + h / 2), (x + w + gap - 0.35, y0 + h / 2),
                                         arrowstyle="-|>", mutation_scale=14, lw=1.8, color=SLATE))
    ax.text(2, 33.2, "Pipeline CI/CD — GitHub Actions run 51389859849 (4/4 job SUCCESS)", fontsize=13, fontweight="bold", color=NAVY, va="center")
    ax.text(136, 33.2, "main → :latest  •  tag v1.0 → :v1.0", fontsize=9.5, color=SLATE, ha="right", va="center")
    ax.text(2, 2.2, "Mọi lần push main / tag v* đều chạy test trước khi build image; deploy dùng Azure control plane (không cần mở SSH 22 cho GitHub runner).",
            fontsize=8.6, color=SLATE, va="center")
    save(fig, "ci-pipeline.png")


# 5) Self-registration flow ---------------------------------------------------
def signup_flow_chart():
    fig, ax = plt.subplots(figsize=(13, 4.0))
    ax.set_xlim(0, 134)
    ax.set_ylim(0, 40)
    ax.axis("off")

    steps = [
        ("Người dùng", ["/library/login", "bấm Create Account", "→ /library/register"], "#e0f2fe", "#0284c7"),
        ("Form đăng ký", ["username, email (tùy chọn)", "password + xác nhận", "validate phía client"], "#e0f2fe", "#0284c7"),
        ("POST /api/v1/register", ["form.Register (4 field)", "body ≤ 64 KB, no-store", "rate limit Login + Auth"], "#ede9fe", "#7c3aed"),
        ("Xử lý an toàn", ["validate username/email/pass", "trùng → 409 · quota → 403", "không bind role/SuperAdmin"], "#fef3c7", "#d97706"),
        ("Tạo user & đăng nhập", ["provider=default, role=admin", "SuperAdmin=false", "CanLogin=true → 201", "/api/v1/session → /library"], "#dcfce7", "#059669"),
    ]
    w, h, gap, x0, y0 = 23.5, 25, 3.2, 1.5, 6.5
    for i, (title, lines, bg, ec) in enumerate(steps):
        x = x0 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle="round,pad=0.22,rounding_size=0.9", fc=bg, ec=ec, lw=1.5))
        ax.text(x + w / 2, y0 + h - 2.0, title, ha="center", va="top", fontsize=9.8, fontweight="bold", color=NAVY)
        ax.text(x + w / 2, y0 + h - 6.4, "\n".join(lines), ha="center", va="top", fontsize=7.9, color="#334155", linespacing=1.55)
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.25, y0 + h / 2), (x + w + gap - 0.25, y0 + h / 2),
                                         arrowstyle="-|>", mutation_scale=13, lw=1.7, color=SLATE))
    ax.text(1.5, 36.7, "Luồng tự đăng ký tài khoản (Phần B) — bật bằng PHOTOPRISM_SIGNUP=true", fontsize=13, fontweight="bold", color=NAVY, va="center")
    ax.text(1.5, 2.4, "Khi tắt signup (hoặc AUTH_MODE=public): API trả 403 Registration disabled, trang /library/register chuyển về /library/login.",
            fontsize=8.7, color=SLATE, va="center")
    save(fig, "signup-flow.png")


if __name__ == "__main__":
    cost_chart()
    loadtest_chart()
    monitoring_chart()
    pipeline_chart()
    signup_flow_chart()
