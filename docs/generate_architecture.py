"""Generate docs/architecture.png for MyPhotoX (run: python docs/generate_architecture.py)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "architecture.png"

BG = "#0b1220"
AZURE = "#12284a"
AZURE_EDGE = "#3b82f6"
VM_BG = "#0e2036"
BOX = "#1b2c4a"
BOX_EDGE = "#60a5fa"
GREEN = "#10b981"
AMBER = "#f59e0b"
PURPLE = "#a78bfa"
PINK = "#f472b6"
CYAN = "#22d3ee"
TEXT = "#e5eefb"
MUTED = "#b6c6de"

fig, ax = plt.subplots(figsize=(20, 11.5), dpi=150)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 210)
ax.set_ylim(0, 115)
ax.axis("off")


def panel(x, y, w, h, fc, ec, ls="-", lw=1.8, radius=1.4, alpha=0.98, z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.2,rounding_size={radius}",
                       linewidth=lw, edgecolor=ec, facecolor=fc, linestyle=ls, alpha=alpha, zorder=z)
    ax.add_patch(p)


def box(x, y, w, h, title, lines=None, fc=BOX, ec=BOX_EDGE, tfs=11.2, fs=8.6, tc=TEXT, lw=1.7):
    panel(x, y, w, h, fc, ec, lw=lw, radius=1.1)
    ax.text(x + w / 2, y + h - 1.9, title, ha="center", va="top", color=tc,
            fontsize=tfs, fontweight="bold", zorder=3)
    if lines:
        ax.text(x + w / 2, y + h - 5.1, "\n".join(lines), ha="center", va="top", color=MUTED,
                fontsize=fs, linespacing=1.38, zorder=3)


def arrow(p1, p2, color=CYAN, label=None, lpos=None, lfs=8.2, lw=2.0, rad=0.0, ls="-", ha="center"):
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=15, linewidth=lw,
                        color=color, connectionstyle=f"arc3,rad={rad}", linestyle=ls, zorder=4)
    ax.add_patch(a)
    if label:
        if lpos is None:
            lpos = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 1.5)
        ax.text(lpos[0], lpos[1], label, ha=ha, va="center", color=color, fontsize=lfs,
                fontweight="bold", zorder=5,
                bbox=dict(boxstyle="round,pad=0.28", fc=BG, ec="none", alpha=0.9))


# Header
ax.text(4, 111.2, "MyPhotoX — Kiến trúc triển khai trên Microsoft Azure", fontsize=22, fontweight="bold", color=TEXT, va="center")
ax.text(4, 107.2, "PhotoPrism Lite  •  Go 1.27 + Vue 3/Vuetify 4  •  PostgreSQL 16  •  Docker  •  Caddy HTTPS  •  Prometheus/Grafana/Loki  •  GitHub Actions CI/CD",
        fontsize=10.8, color=MUTED, va="center")

# Users
box(4, 74, 31, 22, "Người dùng / Trình duyệt",
    ["HTTPS 443", "20-24-207-66.sslip.io", "/library/register  •  /library", "Grafana (basic auth)"],
    fc="#172554", ec=CYAN, tfs=11.4, fs=8.8)

# GitHub Actions
box(154, 68, 52, 32, "GitHub Actions CI/CD",
    ["Trigger: push main / tag v1.0",
     "ci-frontend: scan-xss + Vite build",
     "ci-backend: vet + build + go test",
     "cd-docker: push GHCR :latest / :v1.0 / sha-*",
     "deploy-azure: az vm run-command → pull image",
     "→ restart myphotox → kiểm tra /health HTTPS"],
    fc="#1e1b4b", ec=PURPLE, tfs=11.6, fs=8.5)

# GHCR
box(154, 38, 52, 22, "GitHub Container Registry (GHCR)",
    ["ghcr.io/quanq026/myphotox", "tags: v1.0  •  latest  •  sha-<commit>", "Alpine 3.23  •  ~490 MB  •  public pull"],
    fc="#0f2a2a", ec=GREEN, tfs=11.0, fs=8.8)

# Azure Monitor / Budget
box(154, 10, 52, 22, "Azure Monitor & Budget",
    ["Metric VM: CPU, RAM, network, disk", "Budget: myphotox-monthly-budget = $30/tháng",
     "Alert email 50% / 80% / 100%", "Chi phí ước tính thực tế ~$44,45/tháng"],
    fc="#2a2212", ec=AMBER, tfs=11.2, fs=8.7)

# Azure RG boundary
panel(38, 7, 104, 94, AZURE, AZURE_EDGE, ls="--", lw=2.0, radius=1.8, alpha=0.55, z=1)
ax.text(41, 98.2, "Azure Resource Group: rg-myphotox-prod  (region: eastasia)", fontsize=12.4, fontweight="bold", color="#93c5fd", va="center", zorder=3)

# Public IP / NSG strip
box(43, 86, 94, 8.6, "Public IP tĩnh Standard: 20.24.207.66   •   NSG: 80/443 Internet, 22 chỉ IP quản trị",
    ["FQDN: myphotox-quanq026.eastasia.cloudapp.azure.com"], fc="#173457", ec=AZURE_EDGE, tfs=9.8, fs=8.3)

# VM boundary
panel(43, 11, 94, 71.5, VM_BG, "#38bdf8", lw=1.8, radius=1.4, alpha=0.95, z=2)
ax.text(45.5, 79.2, "Azure VM: vm-myphotox  •  Standard_B2als_v2 (2 vCPU, 4 GB RAM)  •  Ubuntu 24.04  •  StandardSSD 30 GB",
        fontsize=9.6, fontweight="bold", color="#7dd3fc", va="center", zorder=3)

# Caddy
box(46, 44, 26, 30, "Caddy 2 (container)",
    ["listen :80 / :443", "Let's Encrypt TLS tự động",
     "app: 20-24-207-66.sslip.io", "grafana.*: basic auth",
     "reverse_proxy :2342 (app)", "reverse_proxy :3000 (Grafana)"],
    fc="#3b1d4f", ec="#c084fc", tfs=11.0, fs=8.6)

# App
box(78, 44, 55, 30, "myphotox (container :2342)",
    ["Go 1.27 API (Gin/GORM) + Vue 3/Vuetify 4",
     "PHOTOPRISM_SIGNUP=true → POST /api/v1/register",
     "AUTH_MODE=password  •  admin + demo",
     "role admin  •  SuperAdmin=false  •  rate limit + audit",
     "healthcheck /api/v1/status  •  /health"],
    fc="#0c2d3e", ec=CYAN, tfs=11.2, fs=8.55)

# PostgreSQL
box(46, 12, 32, 26, "PostgreSQL 16 (container)",
    ["myphotox-postgres", "127.0.0.1:5432 (nội bộ Docker)",
     "DB myphotox • user myphotoxadmin", "volume /opt/myphotox/postgres",
     "backup cron 02:30: pg_dump -Fc"],
    fc="#12304a", ec="#38bdf8", tfs=10.8, fs=8.5)

# Monitoring
box(84, 12, 49, 26, "Giám sát & log (containers)",
    ["Prometheus :9090 • node-exporter • cAdvisor",
     "Grafana :3000 (3 dashboard có sẵn)",
     "Loki :3100 • Promtail thu log container",
     "Scrape app /health, node, cAdvisor, PostgreSQL",
     "Đã kiểm chứng: Prometheus up, Loki có log app"],
    fc="#1f2937", ec=AMBER, tfs=10.8, fs=8.45)

# Arrows
arrow((35.2, 84), (49, 74.2), color=CYAN, label="HTTPS 443", lpos=(36.5, 79.5), lfs=8.4)
arrow((72.2, 59), (77.8, 59), color=PINK, label="127.0.0.1:2342", lpos=(75, 63.0), lfs=7.4)
arrow((92, 43.8), (66, 38.2), color="#38bdf8", label="TCP 5432", lpos=(82, 41.5), lfs=8.2, rad=-0.08)
arrow((112, 43.8), (112, 38.2), color=AMBER, label="metrics / logs", lpos=(121.5, 40.8), lfs=8.0)
arrow((154, 72), (133.2, 68), color=PURPLE, label="az vm run-command", lpos=(146, 73.8), lfs=7.6)
arrow((154, 52), (133.2, 56), color=GREEN, label="docker pull", lpos=(146.5, 51.8), lfs=7.9)
arrow((180, 67.8), (180, 60.2), color=PURPLE, label="docker push", lpos=(189, 64.0), lfs=8.2)
arrow((154, 22), (133.2, 24), color=AMBER, label="metrics / budget", lpos=(146.5, 26.4), lfs=7.6, ls="--")

# Footer
ax.text(4, 3.2, "Luồng chính:  HTTPS → Caddy :443 → myphotox :2342 → PostgreSQL :5432 (nội bộ)   |   CI/CD: GitHub Actions → GHCR → Azure VM (qua Azure control plane, không cần mở SSH 22 cho runner)   |   Bí mật chỉ nằm trong .env/db.env trên VM (chmod 600), không lưu trong repo.",
        fontsize=8.7, color=MUTED, va="center")

fig.tight_layout(pad=0.25)
fig.savefig(OUT, facecolor=BG, bbox_inches="tight")
print(f"saved {OUT} ({OUT.stat().st_size} bytes)")
