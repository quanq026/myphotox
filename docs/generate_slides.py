"""Generate docs/slides.pptx — 17-slide Vietnamese deck for the MyPhotoX project.

Run from repository root: python docs/generate_slides.py
Requires: python-pptx, pillow. Theme helpers live in docs/slides_lib.py.
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

from slides_lib import (
    AMBER, AMBER_BG, BLUE, BORDER, CYAN, DECK_TOTAL, FONT_BODY, FONT_HEAD, FONT_MONO,
    GREEN, GREEN_BG, ICE, INK, LIGHT, LINE, MUTED, NAVY, NAVY_DARK, NAVY_SOFT, PALE,
    RED, RED_BG, SKY, SLATE, SLIDE_H, SLIDE_W, STATUS, TEAL, WHITE, add_table, card,
    chip, footer, header, kpi_row, notes, pic_fit, rect, set_bg, text,
)

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "slides.pptx"

prs = Presentation()
prs.slide_width = Inches(SLIDE_W)
prs.slide_height = Inches(SLIDE_H)
BLANK = prs.slide_layouts[6]


def new_slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    set_bg(s, bg)
    return s


# =========================================================================
# 01 — Cover
# =========================================================================
s = new_slide(NAVY_DARK)
circle = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.55), Inches(-2.4), Inches(6.5), Inches(6.5))
circle.fill.solid(); circle.fill.fore_color.rgb = NAVY; circle.line.fill.background(); circle.shadow.inherit = False
circle2 = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(11.3), Inches(3.6), Inches(3.7), Inches(3.7))
circle2.fill.solid(); circle2.fill.fore_color.rgb = NAVY_SOFT; circle2.line.fill.background(); circle2.shadow.inherit = False
rect(s, 0, 0, 0.10, SLIDE_H, CYAN)

text(s, 0.78, 0.56, 9.5, 0.3,
     [{"text": "BÁO CÁO ĐỒ ÁN  •  CLOUD COMPUTING  •  12/2026", "size": 11.5, "bold": True,
       "color": CYAN, "font": FONT_HEAD}], margin=0.0)
text(s, 0.72, 1.30, 8.5, 1.05,
     [{"text": "MyPhotoX", "size": 58, "bold": True, "color": WHITE, "font": FONT_HEAD}], margin=0.0)
COVER_FG = RGBColor(0xE2, 0xE8, 0xF0)
text(s, 0.78, 2.42, 9.8, 1.05, [
    {"text": "Triển khai ứng dụng quản lý ảnh & video cá nhân", "size": 21, "bold": True,
     "color": COVER_FG, "font": FONT_HEAD, "space_after": 2},
    {"text": "trên nền tảng Microsoft Azure", "size": 21, "bold": True,
     "color": COVER_FG, "font": FONT_HEAD},
], margin=0.0)
rect(s, 0.80, 3.62, 1.7, 0.06, CYAN)
text(s, 0.78, 3.84, 10.6, 0.72, [
    {"text": "PhotoPrism Lite fork  •  Docker  •  PostgreSQL 16  •  HTTPS Let's Encrypt  •  Prometheus / Grafana / Loki",
     "size": 11.5, "color": PALE, "space_after": 3},
    {"text": "Backup/Restore kiểm chứng  •  CI/CD GitHub Actions  •  Tự đăng ký tài khoản (Phần B)  •  IaC Bicep",
     "size": 11.5, "color": PALE},
], margin=0.0)

cover_kpis = [
    ("HTTPS", "Let's Encrypt", "20-24-207-66.sslip.io"),
    ("Docker", "Alpine 3.23 • ~490 MB", "GHCR image :v1.0"),
    ("CI/CD", "4/4 job PASS", "test → build → deploy Azure"),
    ("k6", "810/810 check • 0% lỗi", "30 VUs • p95 5,43 ms"),
]
cw, gap, cy, ch = 2.86, 0.15, 4.72, 1.12
for i, (head, l1, l2) in enumerate(cover_kpis):
    cx = 0.78 + i * (cw + gap)
    rect(s, cx, cy, cw, ch, NAVY_SOFT, RGBColor(0x1E, 0x3A, 0x5A), radius=0.08)
    rect(s, cx, cy, cw, 0.05, CYAN)
    text(s, cx + 0.18, cy + 0.12, cw - 0.3, 0.34,
         [{"text": head, "size": 15, "bold": True, "color": WHITE, "font": FONT_HEAD}], margin=0.0)
    text(s, cx + 0.18, cy + 0.49, cw - 0.3, 0.28,
         [{"text": l1, "size": 9.5, "bold": True, "color": SKY}], margin=0.0)
    text(s, cx + 0.18, cy + 0.76, cw - 0.3, 0.28,
         [{"text": l2, "size": 8.8, "color": PALE}], margin=0.0)

rect(s, 0, 6.26, SLIDE_W, 1.24, RGBColor(0x0F, 0x22, 0x38))
rect(s, 0, 6.26, SLIDE_W, 0.04, CYAN)
cover_info = [
    (0.78, "THÀNH VIÊN THỰC HIỆN", "Trần Quân (quanq026)  •  100%"),
    (4.55, "ỨNG DỤNG CÔNG KHAI", "https://20-24-207-66.sslip.io"),
    (8.35, "MÃ NGUỒN", "github.com/quanq026/myphotox"),
    (10.95, "PHIÊN BẢN", "v1.0  •  24/12/2026"),
]
for cx, lab, val in cover_info:
    text(s, cx, 6.52, 3.7, 0.25, [{"text": lab, "size": 8, "bold": True, "color": PALE}], margin=0.0)
    text(s, cx, 6.78, 3.9 if cx < 10 else 2.1, 0.4, [{"text": val, "size": 11, "bold": True, "color": WHITE}], margin=0.0)
text(s, 0.78, 7.20, 11.9, 0.22, [{"text": "Tài liệu kèm theo: README.md  •  docs/report.pdf  •  docs/test-results.md  •  docs/contributions.md  •  docs/video-script.md",
                                    "size": 7.8, "color": MUTED}], margin=0.0)
notes(s, "Xin chào thầy/cô và các bạn. Nhóm trình bày đồ án MyPhotoX: ứng dụng quản lý ảnh và video cá nhân, "
         "được đóng gói bằng Docker và triển khai công khai trên Microsoft Azure tại địa chỉ https://20-24-207-66.sslip.io. "
         "Điểm nhấn: hạ tầng thật đang chạy, có HTTPS Let's Encrypt, PostgreSQL 16, backup/restore đã kiểm chứng, "
         "CI/CD 4 job tự động và luồng tự đăng ký tài khoản ở Phần B. Toàn bộ minh chứng nằm trong thư mục docs/evidence.")

# =========================================================================
# 02 — Agenda
# =========================================================================
s = new_slide()
header(s, "Nội dung trình bày", "Từ yêu cầu đề bài đến hệ thống vận hành thực tế", 2)
agenda = [
    ("01", "Đề bài & phạm vi", "Yêu cầu bắt buộc, 5 tiêu chí điểm cộng và trạng thái đạt"),
    ("02", "Kiến trúc hệ thống", "Single VM Docker: Caddy, MyPhotoX, PostgreSQL 16, monitoring"),
    ("03", "Hạ tầng Azure & IaC", "VNet/NSG/Public IP/VM B2als_v2 — Bicep build + validate"),
    ("04", "Đóng gói Docker & CSDL", "Dockerfile 3 stage, image GHCR v1.0, PostgreSQL local"),
    ("05", "HTTPS, bảo mật & secret", "Let's Encrypt, HTTP 308, .env.example, chmod 600, chống mass assignment"),
    ("06", "Giám sát, log & chi phí", "Prometheus / Grafana / Loki, Azure Monitor, budget $30, ~$44,45/tháng"),
    ("07", "CI/CD & Phần B", "4 job GitHub Actions; self-registration backend + frontend + test"),
    ("08", "Kiểm thử, phát hành & dọn dẹp", "T1–T7, k6, tag v1.0 và scripts/destroy.ps1"),
]
for i, (num, title, sub) in enumerate(agenda):
    col, row = divmod(i, 4)
    x = 0.62 + col * (5.955 + 0.18)
    y = 1.58 + row * 1.245
    rect(s, x, y, 5.955, 1.08, WHITE, BORDER, radius=0.07)
    rect(s, x, y, 0.06, 1.08, CYAN if col == 0 else BLUE, radius=0.5)
    text(s, x + 0.20, y + 0.26, 0.72, 0.5, [{"text": num, "size": 22, "bold": True, "color": ICE if False else TEAL, "font": FONT_HEAD}], margin=0.0)
    text(s, x + 0.95, y + 0.14, 4.85, 0.34, [{"text": title, "size": 13.5, "bold": True, "color": NAVY, "font": FONT_HEAD}], margin=0.0)
    text(s, x + 0.95, y + 0.52, 4.85, 0.45, [{"text": sub, "size": 9.8, "color": SLATE}], margin=0.0)
notes(s, "Bài trình bày gồm 8 phần: bắt đầu từ yêu cầu đề bài, đi qua kiến trúc và hạ tầng Azure, "
         "cách đóng gói Docker và lựa chọn PostgreSQL 16 local, HTTPS và bảo mật, giám sát và chi phí, "
         "CI/CD cùng tính năng tự đăng ký ở Phần B, cuối cùng là kết quả kiểm thử, phát hành v1.0 và quy trình dọn tài nguyên.")

# =========================================================================
# 03 — Requirements matrix
# =========================================================================
s = new_slide()
header(s, "Đề bài & trạng thái", "Đáp ứng đủ yêu cầu bắt buộc và cả 5 tiêu chí điểm cộng", 3)
rows3 = [
    ["Yêu cầu / tiêu chí", "Trạng thái", "Minh chứng chính"],
    ["URL công khai HTTPS + domain", "ĐẠT", "https://20-24-207-66.sslip.io — Let's Encrypt; HTTP 308 → HTTPS"],
    ["Ứng dụng đóng gói Docker", "ĐẠT", "Dockerfile 3 stage (Alpine 3.23) • image GHCR ghcr.io/quanq026/myphotox:v1.0"],
    ["CSDL PostgreSQL/MySQL/MongoDB hoặc managed (không SQLite production)", "ĐẠT", "PostgreSQL 16 container myphotox-postgres • volume /opt/myphotox/postgres"],
    ["Secret qua biến môi trường, không đưa lên Git", "ĐẠT", ".env.example chỉ giá trị mẫu • .env / db.env chmod 600 trên VM • .gitignore + .dockerignore"],
    ["Log + ít nhất 1 metric", "ĐẠT", "Loki / Promtail + Caddy access log • Prometheus + node-exporter + cAdvisor + Grafana • Azure Monitor"],
    ["Cảnh báo ngân sách + ước tính chi phí", "ĐẠT", "Azure Budget $30/tháng alert 50/80/100% • ước tính $44,45/tháng (Azure Retail Prices API)"],
    ["T1–T7 • backup/restore • redeploy • dọn tài nguyên", "ĐẠT", "T1–T7 PASS • dump 395 KB restore khớp 4 bảng • run 51405559816 DEPLOY_OK • scripts/destroy.ps1"],
    ["Điểm cộng: CI/CD (+0,5)", "ĐẠT", "4 job: Frontend CI • Backend CI (go vet, go build, go test) • Docker CD GHCR • Deploy Azure VM"],
    ["Điểm cộng: HTTPS (+0,25) & backup/restore (+0,25)", "ĐẠT", "Cert CN=20-24-207-66.sslip.io • restore: photos 1185, albums 7, files 1192, auth_users 4"],
    ["Điểm cộng: IaC (+0,5) & load test (+0,25)", "ĐẠT", "infra/main.bicep + main.json (build + validate OK) • k6 30 VUs: 810/810 check, p95 5,43 ms"],
]
rows3 = [[dict(text=c, color=GREEN if (ri > 0 and ci == 1) else (WHITE if ri == 0 else INK),
               bold=(ri == 0 or ci == 1 or ci == 0),
               fill=GREEN_BG if (ri > 0 and ci == 1) else (NAVY if ri == 0 else (LIGHT if ri % 2 == 0 else WHITE)))
          for ci, c in enumerate(r)] for ri, r in enumerate(rows3)]
add_table(s, 0.62, 1.50, 12.09, 4.55, rows3, [3.55, 0.95, 7.59], font_size=8.7, header_size=9.2,
          row_height=[0.34] + [0.41] * 10, pad=0.06)
rect(s, 0.62, 6.28, 12.09, 0.62, GREEN_BG, RGBColor(0xA7, 0xF3, 0xD0), radius=0.12)
chip(s, 0.78, 6.40, 1.7, 0.38, "10/10 + 5/5", fill=GREEN, color=WHITE, size=10.5)
text(s, 2.66, 6.36, 9.85, 0.46, [{"text": "Yêu cầu bắt buộc và toàn bộ 5 tiêu chí điểm cộng đều đạt — số liệu lấy từ lần chạy thực tế ngày 23–24/12/2026 (docs/test-results.md).",
                                   "size": 10.2, "color": INK}], anchor=MSO_ANCHOR.MIDDLE, margin=0.0)
notes(s, "Bảng này đối chiếu trực tiếp với rubric của đề bài. Có 10 yêu cầu bắt buộc và 5 tiêu chí điểm cộng; "
         "tất cả đều đạt. Minh chứng nằm trong docs/test-results.md và docs/evidence: T1–T7, backup/restore, HTTPS, "
         "CI run 51405559816, chi phí và k6. Lưu ý chi phí ước tính 44,45 USD mỗi tháng đến từ Azure Retail Prices API.")

# =========================================================================
# 04 — Architecture
# =========================================================================
s = new_slide()
header(s, "Kiến trúc hệ thống", "Một VM Azure, Docker tách biệt trách nhiệm", 4)
pic_fit(s, ROOT / "architecture.png", 0.42, 1.46, 8.5, 5.45)
arch_cards = [
    ("Luồng truy cập", "Internet → Caddy 443 (TLS) → myphotox 127.0.0.1:2342 → PostgreSQL 16 (postgres:5432)"),
    ("Dữ liệu & backup", "Volume /opt/myphotox/postgres • pg_dump -Fc cron 02:30 UTC/ngày • giữ 14 ngày"),
    ("Giám sát", "Prometheus • node-exporter • cAdvisor • Grafana 11 • Loki/Promtail • Azure Monitor + Budget"),
    ("CI/CD", "GitHub Actions → GHCR → az vm run-command → recreate myphotox → kiểm tra HTTPS /health"),
]
for i, (t, b) in enumerate(arch_cards):
    card(s, 9.05, 1.55 + i * 1.325, 3.66, 1.22, title=t, body=b, accent=[CYAN, BLUE, TEAL, GREEN][i],
         title_size=11, body_size=9.4, pad=0.14)
notes(s, "Sơ đồ cho thấy mọi traffic đi qua Caddy phụ trách TLS, sau đó chuyển vào ứng dụng myphotox đang bind loopback 2342. "
         "Ứng dụng kết nối PostgreSQL 16 qua mạng nội bộ Docker. Các container giám sát chạy cùng VM. "
         "CI/CD không dùng SSH từ GitHub runner mà gọi Azure control plane (az vm run-command) để pull image và recreate container.")

# =========================================================================
# 05 — Azure infra + IaC
# =========================================================================
s = new_slide()
header(s, "Hạ tầng Azure & Infrastructure as Code", "Hạ tầng khai báo bằng Bicep, kiểm tra hợp lệ trước khi triển khai", 5)
rows5 = [
    ["Tài nguyên", "Cấu hình / giá trị thực tế"],
    ["Resource group / region", "rg-myphotox-prod  •  eastasia"],
    ["VM vm-myphotox", "Standard_B2als_v2 (2 vCPU, 4 GB RAM) • Ubuntu 24.04 LTS • OS disk StandardSSD 30 GB"],
    ["Public IP tĩnh", "Standard Static 20.24.207.66 • DNS myphotox-quanq026.eastasia.cloudapp.azure.com"],
    ["Mạng & NSG", "VNet 10.0.0.0/16, subnet default • vào 22 chỉ từ IP quản trị /32 • 80/443 Internet • 5432 không mở"],
    ["Container", "myphotox (GHCR) :2342 • myphotox-postgres (postgres:16) :5432 • caddy :80/443 + monitoring stack"],
]
add_table(s, 0.62, 1.52, 6.95, 4.9, rows5, [1.55, 5.4], font_size=9.0, header_size=9.6,
          row_height=[0.36, 0.40, 0.62, 0.62, 0.62, 0.62], bold_col0=True, pad=0.07)
kpi_row(s, 5.62, [("20.24.207.66", "IP tĩnh Standard"), ("30 GB", "OS SSD • đã dùng 24%"), ("~$44,45", "USD/tháng ước tính")],
        x=0.62, w=6.95, h=0.92, value_size=15, label_size=8.6, accent=BLUE)

card(s, 7.82, 1.52, 4.89, 2.46, "IaC trong repo (đã loại bỏ secret)",
     [{"runs": [("infra/main.bicep — ", {"bold": True, "color": NAVY}), ("VNet/Subnet, NSG, Public IP, NIC, VM + cloud-init", {})]},
      {"runs": [("infra/cloud-init.yaml — ", {"bold": True, "color": NAVY}), ("cài Docker Engine, tạo /opt/myphotox/...", {})]},
      {"runs": [("infra/main.json — ", {"bold": True, "color": NAVY}), ("ARM biên dịch từ Bicep (CLI 0.50.24)", {})]},
      {"runs": [("main.parameters.example.json — ", {"bold": True, "color": NAVY}), ("IP mẫu 203.0.113.10, khóa thay thế", {})]}],
     accent=BLUE, title_size=11.8, body_size=9.4, pad=0.15)
card(s, 7.82, 3.42 + 0.20, 4.89, 1.38, "Kiểm tra trước khi triển khai",
     ["az bicep build → exit 0", "az deployment group validate → provisioningState: Succeeded",
      "Tái tạo: az deployment group create + truyền sshPublicKey, sshAllowedIp thật"],
     accent=GREEN, title_size=11.8, body_size=9.2, pad=0.15)
card(s, 7.82, 5.22, 4.89, 1.2, "Dọn dẹp sau khi chấm",
     "scripts/destroy.ps1 hoặc az group delete -n rg-myphotox-prod --yes --no-wait — dừng phát sinh phí VM, disk, IP tĩnh.",
     accent=AMBER, fill=AMBER_BG, border=RGBColor(0xFD, 0xE6, 0x8A), title_color=AMBER,
     body_color=INK, title_size=11.8, body_size=9.4, pad=0.15)
notes(s, "Hạ tầng gồm resource group rg-myphotox-prod ở East Asia với một VM Standard_B2als_v2, IP tĩnh và NSG tối thiểu. "
         "Toàn bộ được mô tả lại bằng Bicep trong thư mục infra, đã build ra main.json và validate thành công với tham số mẫu. "
         "Khi cần tái tạo, chỉ việc truyền khóa SSH công khai và IP quản trị thật. Cuối đợt chấm chạy scripts/destroy.ps1 để xóa nhóm tài nguyên.")

# =========================================================================
# 06 — Docker packaging
# =========================================================================
s = new_slide()
header(s, "Đóng gói ứng dụng", "Dockerfile multi-stage: image Lite ~490 MB trên nền Alpine", 6)
stages = [
    ("STAGE 1  •  node:24-alpine", "Build frontend", "npm workspace frontend • Vite 8 + Vuetify 4 • precompress gzip/zstd • security:scan-xss"),
    ("STAGE 2  •  golang:1.27-alpine", "Build backend", "CGO + libvips cho xử lý ảnh • go build -trimpath -ldflags '-s -w' • bản Lite bỏ TensorFlow"),
    ("STAGE 3  •  alpine:3.23", "Runtime", "Binary myphotox + static frontend • ~490 MB • HEALTHCHECK /api/v1/status • chạy non-root"),
]
for i, (kick, t, b) in enumerate(stages):
    x = 0.62 + i * (3.83 + 0.30)
    rect(s, x, 1.55, 3.83, 1.62, WHITE, BORDER, radius=0.07)
    rect(s, x, 1.55, 3.83, 0.40, NAVY, radius=0.14)
    rect(s, x, 1.80, 3.83, 0.15, NAVY)
    text(s, x + 0.16, 1.58, 3.55, 0.34, [{"text": kick, "size": 9.4, "bold": True, "color": CYAN, "font": FONT_MONO}], anchor=MSO_ANCHOR.MIDDLE, margin=0.0)
    text(s, x + 0.16, 2.04, 3.5, 0.3, [{"text": t, "size": 12.5, "bold": True, "color": NAVY, "font": FONT_HEAD}], margin=0.0)
    text(s, x + 0.16, 2.37, 3.52, 0.72, [{"text": b, "size": 9.2, "color": SLATE, "line_spacing": 1.03}], margin=0.0)
    if i < 2:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 3.86), Inches(2.18), Inches(0.24), Inches(0.28))
        ar.fill.solid(); ar.fill.fore_color.rgb = CYAN; ar.line.fill.background(); ar.shadow.inherit = False

card(s, 0.62, 3.40, 5.94, 1.86, "Ứng dụng MyPhotoX — PhotoPrism Lite fork",
     [{"runs": [("Frontend: ", {"bold": True, "color": NAVY}), ("Vue 3 • Vuetify 4 • Vite 8 • vue-gettext (en/vi) • service worker", {})]},
      {"runs": [("Backend: ", {"bold": True, "color": NAVY}), ("Go 1.27.5 • Gin • GORM • libvips • FFmpeg • SQLite bỏ ở production", {})]},
      "Tính năng: tải ảnh/video, xem ảnh, album, thư mục, yêu thích, chia sẻ liên kết, tìm kiếm, xuất ZIP, đa ngôn ngữ Anh/Việt."],
     accent=BLUE, title_size=11.8, body_size=9.4, pad=0.15)
card(s, 6.77, 3.40, 5.94, 1.86, "Vận hành production",
     [{"runs": [("docker-compose.prod.yml ", {"bold": True, "color": NAVY}), ("ghim MYPHOTOX_IMAGE_TAG=v1.0; app bind 127.0.0.1:2342, log rotate 10 MB × 3", {})]},
      {"runs": [(".env.example ", {"bold": True, "color": NAVY}), ("chỉ giá trị mẫu; .env thật + db.env nằm trên VM quyền 600", {})]},
      {"runs": [("CSDL: ", {"bold": True, "color": NAVY}), ("PostgreSQL 16 container, volume /opt/myphotox/postgres, healthcheck pg_isready", {})]}],
     accent=TEAL, title_size=11.8, body_size=9.4, pad=0.15)
kpi_row(s, 5.52, [("~490 MB", "image runtime Alpine 3.23"), ("3 stage", "node → golang → alpine"),
                  ("127.0.0.1", "app :2342 • PostgreSQL :5432"), ("1.185 ảnh", "1.192 file • 7 album đã index")],
        x=0.62, w=12.09, h=0.95, value_size=16, label_size=8.8, accent=GREEN)
notes(s, "Ảnh Docker được build 3 stage để giảm kích thước còn khoảng 490 MB: node build frontend, golang build backend với libvips, "
         "và Alpine chạy binary. Bản Lite bỏ TensorFlow nên nhẹ hơn bản đầy đủ. Ứng dụng giữ đủ tính năng quản lý thư viện ảnh; "
         "dữ liệu mẫu gồm 1.185 ảnh, 1.192 file và 7 album đã được index.")

# =========================================================================
# 07 — PostgreSQL & backup/restore
# =========================================================================
s = new_slide()
header(s, "Cơ sở dữ liệu & backup/restore", "PostgreSQL 16 local — tiết kiệm phí, restore kiểm chứng", 7)
card(s, 0.62, 1.52, 5.92, 1.74, "Từ managed sang container local",
     [{"runs": [("Azure Database for PostgreSQL Flexible Server → ", {}), ("myphotox-postgres (postgres:16)", {"bold": True, "color": NAVY})]},
      "Volume /opt/myphotox/postgres • bind 127.0.0.1:5432 • app kết nối host=postgres",
      "Dump từ managed restore vào container khớp: photos 1185, files 1192, albums 6, auth_users 4"],
     accent=BLUE, title_size=11.8, body_size=9.4, pad=0.15)
card(s, 0.62, 3.38, 5.92, 1.72, "Chiến lược backup",
     [{"runs": [("scripts/pg_backup.sh → ", {"bold": True, "color": NAVY}), ("pg_dump --format=custom --no-owner --no-privileges", {})]},
      "Đích: /opt/myphotox/backups/myphotox-YYYYMMDD-HHMMSS.dump • cron 02:30 UTC/ngày, giữ 14 ngày",
      "Script đọc mật khẩu từ /opt/myphotox/db.env (chmod 600) — không hardcode secret trong repo"],
     accent=TEAL, title_size=11.8, body_size=9.4, pad=0.15)
card(s, 0.62, 5.23, 5.92, 1.45, "Restore kiểm chứng hằng lần",
     [{"runs": [("scripts/restore_test.sh: ", {"bold": True, "color": NAVY}), ("tạo DB tạm myphotox_restore_test → pg_restore --exit-on-error → đối chiếu row count → DROP DATABASE", {})]},
      "Kết quả: restore verified OK (temporary database dropped)"],
     accent=GREEN, title_size=11.8, body_size=9.4, pad=0.15, fill=GREEN_BG, border=RGBColor(0xA7, 0xF3, 0xD0))

rows7 = [
    ["Bảng", "Production", "Restore test", "Kết quả"],
    ["photos", "1185", "1185", "PASS"],
    ["albums", "7", "7", "PASS"],
    ["files", "1192", "1192", "PASS"],
    ["auth_users", "4", "4", "PASS"],
]
rows7 = [[dict(text=c, bold=(ci == 0 or ri == 0 or ci == 3),
               color=GREEN if (ri > 0 and ci == 3) else (WHITE if ri == 0 else INK),
               fill=GREEN_BG if (ri > 0 and ci == 3) else (NAVY if ri == 0 else (LIGHT if ri % 2 == 1 else WHITE)))
          for ci, c in enumerate(r)] for ri, r in enumerate(rows7)]
add_table(s, 6.78, 1.52, 5.93, 2.25, rows7, [1.5, 1.45, 1.6, 1.1], font_size=9.6, header_size=9.4,
          row_height=[0.37, 0.36, 0.36, 0.36, 0.36], pad=0.07)
kpi_row(s, 3.95, [("395 KB", "dump custom 20261223-163047"), ("~vài giây", "thời gian restore DB tạm")],
        x=6.78, w=5.93, h=0.9, value_size=17, label_size=8.8, accent=GREEN)
card(s, 6.78, 4.99, 5.93, 1.69, "Đánh giá & rủi ro",
     [{"runs": [("Điểm mạnh: ", {"bold": True, "color": NAVY}), ("backup/restore đã chạy thật, có số liệu đối chiếu 4 bảng, không chỉ cấu hình.", {})]},
      {"runs": [("Rủi ro: ", {"bold": True, "color": AMBER}), ("dump nằm cùng ổ đĩa VM; cần copy định kỳ ra ngoài (đã copy bản mới nhất về máy vận hành).", {})]},
      {"runs": [("Hướng phát triển: ", {"bold": True, "color": NAVY}), ("đẩy dump lên Azure Blob Storage + cảnh báo khi cron thất bại.", {})]}],
     accent=AMBER, fill=AMBER_BG, border=RGBColor(0xFD, 0xE6, 0x8A), title_color=AMBER, body_color=INK,
     title_size=11.8, body_size=9.3, pad=0.15)
notes(s, "Để đúng yêu cầu không dùng SQLite và tiết kiệm chi phí, nhóm chuyển từ Azure managed PostgreSQL sang container PostgreSQL 16 ngay trên VM. "
         "Dữ liệu nằm trong volume riêng và chỉ bind loopback. Script backup dùng pg_dump định dạng custom, chạy cron hằng ngày và giữ 14 ngày. "
         "Quan trọng nhất là restore_test.sh đã tạo DB tạm, restore dump 395 KB và đối chiếu khớp cả 4 bảng: photos 1185, albums 7, files 1192, auth_users 4.")

# =========================================================================
# 08 — HTTPS & security
# =========================================================================
s = new_slide()
header(s, "HTTPS, domain & bảo mật", "TLS tự động với Let's Encrypt; secret tách khỏi mã nguồn", 8)
card(s, 0.62, 1.52, 5.93, 2.22, "TLS & domain công khai",
     [{"runs": [("Caddy 2 ", {"bold": True, "color": NAVY}), ("tự xin/gia hạn Let's Encrypt cho 20-24-207-66.sslip.io và grafana.20-24-207-66.sslip.io", {})]},
      "Chứng chỉ CN=20-24-207-66.sslip.io (issuer Let's Encrypt YE1), hiệu lực 23/12/2026 → 23/03/2027",
      "http:// → HTTP 308 Permanent Redirect → https:// (Server: Caddy)",
      "Grafana bảo vệ 2 lớp: Caddy basic auth + tài khoản Grafana; thiếu auth → HTTP 401"],
     accent=BLUE, title_size=11.8, body_size=9.4, pad=0.15)
card(s, 0.62, 3.90, 5.93, 1.38, "Biên mạng (NSG)",
     ["22 chỉ từ IP quản trị /32 • 80/443 từ Internet",
      "PostgreSQL 5432 và app 2342 chỉ bind loopback trên VM — không lộ trực tiếp ra Internet"],
     accent=TEAL, title_size=11.8, body_size=9.4, pad=0.15)
card(s, 0.62, 5.44, 5.93, 1.24, "Rà soát trước khi push",
     ["Không .env thật, không private key, không connection string đầy đủ trong repo/báo cáo",
      ".gitignore + .dockerignore loại .env*, storage/, node_modules/, build; log/evidence đã che token"],
     accent=GREEN, fill=GREEN_BG, border=RGBColor(0xA7, 0xF3, 0xD0), title_size=11.8, body_size=9.3, pad=0.15)
card(s, 6.78, 1.52, 5.93, 1.86, "Quản lý secret",
     [{"runs": [("Trên VM: ", {"bold": True, "color": NAVY}), ("/opt/myphotox/.env và db.env quyền chmod 600; repo chỉ có .env.example với giá trị mẫu.", {})]},
      {"runs": [("GitHub secret AZURE_CREDENTIALS: ", {"bold": True, "color": NAVY}), ("JSON {clientId, clientSecret, subscriptionId, tenantId} của service principal gh-myphotox-deploy — Contributor trong RG.", {})]},
      {"runs": [("Deploy: ", {"bold": True, "color": NAVY}), ("az vm run-command invoke qua Azure control plane, không mở SSH 22 cho GitHub runner.", {})]}],
     accent=BLUE, title_size=11.8, body_size=9.3, pad=0.15)
card(s, 6.78, 3.55, 5.93, 3.13, "Bảo vệ API tự đăng ký (Phần B)",
     ["Chỉ bật khi PHOTOPRISM_SIGNUP=true hoặc --signup; ở chế độ public / khi tắt → 403 Registration disabled",
      "form.Register chỉ gồm username, password, email, displayName — không bind role, SuperAdmin, CanLogin, id",
      "Body tối đa 64 KB • Cache-Control: no-store • từ chối request đi qua CDN",
      "Rate limit dùng chung bucket limiter.Login + limiter.Auth theo ClientIP; thành công mới hoàn token",
      "Validate username ≤ 64 ký tự, email hợp lệ, mật khẩu 8–72 ký tự; trùng username → 409; vượt quota → 403",
      "Audit log sự kiện tạo tài khoản (không ghi mật khẩu); lỗi trả message key i18n"],
     accent=GREEN, title_size=11.8, body_size=9.3, pad=0.15)
notes(s, "Caddy tự động lo TLS và redirect HTTP sang HTTPS bằng mã 308. Grafana được bảo vệ bằng basic auth của Caddy và tài khoản riêng. "
         "Nguyên tắc bảo mật là secret không bao giờ vào Git: trên VM các file env để quyền 600, repo chỉ có file mẫu. "
         "Với API tự đăng ký, nhóm chống mass assignment bằng form riêng chỉ 4 trường, giới hạn body, rate limit, validate và audit log không ghi mật khẩu.")

# =========================================================================
# 09 — Monitoring & logs
# =========================================================================
s = new_slide()
header(s, "Giám sát, log & metric", "Prometheus + Grafana + Loki cùng metric nền tảng từ Azure Monitor", 9)
pic_fit(s, ASSETS / "monitoring-idle.png", 0.62, 1.46, 12.09, 2.62)
mon_cards = [
    ("Prometheus stack", [
        "node-exporter + cAdvisor + Prometheus + Grafana 11",
        "3/3 target health=up (node, prometheus, cadvisor); query up → 1",
        "3 dashboard provision sẵn: Node Exporter Full, Cadvisor exporter, Docker monitoring",
        "Loki 3.0 + Promtail thu log container và access log Caddy",
    ], BLUE),
    ("Metric mẫu (idle → load)", [
        "CPU node ~2,94–3,98% (max 7,61% quanh load test k6)",
        "RAM sử dụng ~26,16% trên 4 GB (còn ~2,9 GB available)",
        "Disk / dùng 6,6 GB / 29 GB (~24%)",
        "Azure Monitor thu platform metrics VM qua az monitor metrics list",
    ], TEAL),
    ("Log & cảnh báo", [
        "Log app khởi động/shutdown/index + Caddy access log; truy vấn Loki theo label container, filename, job",
        "Grafana database: ok; datasource Prometheus + Loki",
        "Azure Budget myphotox-monthly-budget: $30/tháng, alert Actual 50/80/100% gửi email quantran2k6@gmail.com",
        "Rà soát log 4xx/5xx phục vụ T6/T7 (đã che token, header)",
    ], GREEN),
]
for i, (t, items, accent) in enumerate(mon_cards):
    card(s, 0.62 + i * (3.91 + 0.18), 4.22, 3.91, 2.48, t, items, accent=accent,
         title_size=11.8, body_size=8.9, pad=0.14)
notes(s, "Bộ giám sát chạy cùng VM: Prometheus thu metric từ node-exporter, cAdvisor và chính nó; Grafana có 3 dashboard dựng sẵn; "
         "Loki và Promtail gom log ứng dụng cùng access log Caddy. Biểu đồ cho thấy khi hệ thống nghỉ, CPU dưới 4% và RAM khoảng 26%. "
         "Ngoài ra Azure Monitor thu metric nền tảng và Azure Budget gửi cảnh báo theo ngưỡng 50, 80, 100% của ngân sách 30 USD.")

# =========================================================================
# 10 — Cost & budget
# =========================================================================
s = new_slide()
header(s, "Chi phí & cảnh báo ngân sách", "Chi phí ~$44,45/tháng và budget alert $30/tháng", 10)
pic_fit(s, ASSETS / "cost-breakdown.png", 0.62, 1.48, 7.30, 3.10, border=LINE)
rows10 = [
    ["Khoản mục", "USD/tháng"],
    ["VM Standard_B2als_v2 (730 h × $0,0526)", "38,40"],
    ["OS disk 30 GB Standard SSD LRS (E4)", "2,40"],
    ["Public IP Standard Static (730 h × $0,005)", "3,65"],
    ["PostgreSQL 16 container local", "0,00"],
    ["Monitoring + DNS sslip.io + TLS Let's Encrypt", "0,00"],
    ["Tổng ước tính (chưa gồm VAT)", "44,45"],
]
rows10 = [[dict(text=c, bold=(ci == 1 or ri == 0 or ri == 6),
                color=GREEN if (ri == 6 and ci == 1) else (WHITE if ri == 0 else INK),
                fill=GREEN_BG if (ri == 6 and ci == 1) else (NAVY if ri == 0 else (LIGHT if ri % 2 == 0 else WHITE)))
           for ci, c in enumerate(r)] for ri, r in enumerate(rows10)]
add_table(s, 8.12, 1.48, 4.59, 3.10, rows10, [3.35, 1.24], font_size=9.0, header_size=9.4,
          row_height=[0.38] + [0.45] * 6, pad=0.06)
cost_cards = [
    ("Ngân sách & cảnh báo", [
        {"runs": [("Azure Budget myphotox-monthly-budget: $30/tháng cho rg-myphotox-prod", {"bold": True, "color": NAVY})]},
        "3 alert Actual ở ngưỡng 50% / 80% / 100% → gửi email quantran2k6@gmail.com",
        "Vì chi phí ước tính 44,45 USD > 30 USD, cảnh báo sẽ kích hoạt sớm; có thể nâng lên ~$50 để theo dõi sát chi phí thực tế.",
    ], AMBER, AMBER_BG, RGBColor(0xFD, 0xE6, 0x8A)),
    ("Tiết kiệm nhờ PostgreSQL local", [
        "Bỏ Azure Database for PostgreSQL Flexible Server — tiết kiệm ~$25,68/tháng",
        "PostgreSQL 16 chạy container dùng chung VM/disk, dữ liệu trên volume riêng, vẫn đạt yêu cầu “không SQLite production”.",
        "Monitoring, DNS sslip.io và TLS Let's Encrypt đều 0 USD phụ trội.",
    ], GREEN, GREEN_BG, RGBColor(0xA7, 0xF3, 0xD0)),
    ("Lưu ý & dọn tài nguyên", [
        "Ước tính chưa gồm VAT và băng thông vượt 100 GB/tháng; VM chạy 24/7 nên vẫn phát sinh phí.",
        "Sau khi chấm: chạy scripts/destroy.ps1 hoặc az group delete --name rg-myphotox-prod --yes --no-wait.",
        "Giá lấy ngày 23/12/2026, quy đổi 730 giờ/tháng.",
    ], BLUE, RGBColor(0xEF, 0xF6, 0xFF), RGBColor(0xBF, 0xDB, 0xFE)),
]
for i, (t, body, accent, bg, bd) in enumerate(cost_cards):
    card(s, 0.62 + i * (3.91 + 0.18), 4.82, 3.91, 1.98, t, body, accent=accent, fill=bg, border=bd,
         title_color=NAVY, body_color=INK, title_size=11.6, body_size=8.9, pad=0.14)
notes(s, "Chi phí được tính từ Azure Retail Prices API ngày 23/12/2026: VM khoảng 38,40 USD, đĩa 2,40 USD, IP tĩnh 3,65 USD, "
         "tổng khoảng 44,45 USD mỗi tháng. Việc chuyển PostgreSQL từ managed về container giúp tiết kiệm khoảng 25,68 USD mỗi tháng. "
         "Budget alert đặt 30 USD với các ngưỡng 50, 80, 100% qua email để nhắc chủ động theo dõi, và sau khi chấm sẽ xóa resource group để dừng phí.")

# =========================================================================
# 11 — CI/CD
# =========================================================================
s = new_slide()
header(s, "CI/CD với GitHub Actions", "4 job tự động: test frontend + backend, build GHCR, deploy Azure VM", 11)
pic_fit(s, ASSETS / "ci-pipeline.png", 0.62, 1.44, 12.09, 3.28)
kpi_row(s, 4.78, [("34 s", "Frontend CI — XSS scan + Vite build"), ("68 s", "Backend CI — go vet, build, go test"),
                  ("32 s", "Docker CD — push GHCR :v1.0, :latest, :sha-846c014"), ("45 s", "Deploy Azure VM — DEPLOY_OK + verify version")],
        x=0.62, w=12.09, h=0.92, value_size=18, label_size=8.8, accent=GREEN)
card(s, 0.62, 5.88, 5.94, 0.96, "Sự cố CI & script deploy đã sửa",
     "Thiếu storage/ (run 51388639346) → thêm mkdir -p storage (5803dd9). Script deploy dùng pipefail bị dash báo lỗi → viết lại POSIX sh, in DEPLOY_OK + verify version (846c014).",
     accent=AMBER, fill=AMBER_BG, border=RGBColor(0xFD, 0xE6, 0x8A), title_color=AMBER, body_color=INK,
     title_size=10.8, body_size=8.8, pad=0.13)
card(s, 6.77, 5.88, 5.94, 0.96, "AZURE_CREDENTIALS & deploy không cần SSH",
     "Service principal gh-myphotox-deploy (Contributor trong RG); secret JSON {clientId, clientSecret, subscriptionId, tenantId}. Runner gọi az vm run-command invoke, verify /health + version, không mở cổng 22.",
     accent=BLUE, title_size=10.8, body_size=8.8, pad=0.13)
notes(s, "Workflow CI/CD chạy khi push main, tạo tag v* hoặc pull request. Frontend CI và Backend CI chạy song song; Backend CI có go vet, "
         "go build kiểm tra không link TensorFlow và go test cho signup. Sau khi pass, Docker CD đẩy image lên GHCR, rồi Deploy job dùng "
         "service principal để gọi az vm run-command invoke (script POSIX sh), chờ đúng image mới và in DEPLOY_OK, sau đó kiểm tra /health và version. "
         "Hình minh họa run 51405559816 trên tag v1.0 (4/4 job); sự cố thiếu storage/ ở run đầu và lỗi pipefail của script deploy cũ đều đã được sửa và kiểm chứng.")

# =========================================================================
# 12 — Part B: self-registration flow
# =========================================================================
s = new_slide()
header(s, "Phần B — Tự đăng ký tài khoản", "Từ nút Create Account đến POST /api/v1/register, có kiểm soát bảo mật", 12)
pic_fit(s, ASSETS / "signup-flow.png", 0.62, 1.45, 12.09, 3.08)
signup_cards = [
    ("Backend (Go)", [
        "config: option/flag --signup/env PHOTOPRISM_SIGNUP; SignUp() trả false khi chế độ public; ClientConfig JSON thêm signup",
        "form.Register chỉ 4 trường: username, password, email, displayName — chống mass assignment",
        "POST /api/v1/register: 403 khi tắt • 400 dữ liệu sai • 413 body > 64 KB • 409 trùng username • 201 Account created",
        "User mới: provider=default, role=admin, SuperAdmin=false, CanLogin=true; audit log không ghi mật khẩu",
    ], BLUE),
    ("Frontend (Vue 3)", [
        "register.vue: form username, email, mật khẩu + xác nhận; validate client; POST /api/v1/register với {username, password, email}",
        "Thành công → tự gọi /api/v1/session để đăng nhập → chuyển vào thư viện ảnh",
        "login.vue hiển thị nút Create Account khi signup=true; route /register → truy cập qua /library/register",
        "Sửa overlayResolver chuẩn hóa dấu / trên Windows để npm run build chạy được ở local; CI Linux cũng pass",
    ], TEAL),
    ("Unit test chạy trong Backend CI", [
        "internal/config: SignUp option/flag/env; SignUpEnabled; getter trả false ở chế độ public",
        "internal/form: TestRegister — field role, SuperAdmin, CanLogin, id không được bind",
        "internal/api: TestRegisterUser 10 subtest — RegistrationDisabled (403), JSON lỗi (400), body lớn (413), username/email/password sai (400), trùng (409), Success (201 + login được), PrivilegedFieldsIgnored",
    ], GREEN),
]
for i, (t, body, accent) in enumerate(signup_cards):
    card(s, 0.62 + i * (3.91 + 0.18), 4.62, 3.91, 2.20, t, body, accent=accent,
         title_size=11.4, body_size=8.7, pad=0.13)
notes(s, "Phần B bổ sung luồng tự đăng ký. Khi bật PHOTOPRISM_SIGNUP, API config trả signup=true, giao diện hiện nút Create Account ở trang đăng nhập. "
         "Trang đăng ký gọi POST /api/v1/register; backend dùng form riêng chỉ bind 4 trường an toàn, kiểm tra trùng username, quota, validate, rate limit và trả 201. "
         "Sau đó frontend tự đăng nhập bằng tài khoản vừa tạo. Có unit test cho config, form và 10 tình huống API, tất cả chạy trong Backend CI.")

# =========================================================================
# 13 — Part B: production verification
# =========================================================================
s = new_slide()
header(s, "Kiểm chứng trên production", "Luồng tự đăng ký chạy thật trên HTTPS, dữ liệu ghi đúng PostgreSQL", 13)
rows13 = [
    ["Kiểm tra", "Kết quả thực tế"],
    ["GET /api/v1/config", "200 • signup=true, authMode=password"],
    ["GET /library/register", "200 • 16.678 bytes • tải app bundle static/build/app.*"],
    ["POST /api/v1/register (hợp lệ)", "201 • {\"code\":201,\"message\":\"Account created\"}"],
    ["Đăng ký trùng / mật khẩu ngắn / email sai", "409 (trùng) • 400 (mật khẩu ngắn, email sai) — unit test xác nhận"],
    ["POST /api/v1/session (user mới)", "200 • token 48 ký tự • role=admin, superAdmin=false, canLogin=true"],
    ["GET /api/v1/photos?count=3", "200 • trả 3 ảnh bằng token của user vừa tạo"],
    ["PostgreSQL auth_users", "signup1798046695 | admin | f | t • tổng 7 user (4 gốc + 3 test signup)"],
    ["Payload chứa role, SuperAdmin, CanLogin, id", "Bị bỏ qua hoàn toàn • user vẫn admin và SuperAdmin=false"],
]
add_table(s, 0.62, 1.52, 7.72, 4.95, rows13, [2.45, 5.27], font_size=8.9, header_size=9.4,
          row_height=[0.36] + [0.52] * 8, bold_col0=True, pad=0.06)
side_cards = [
    ("Minh chứng", [
        {"runs": [("docs/evidence/T2-signup-flow.txt", {"font": FONT_MONO, "bold": True, "color": NAVY, "size": 8.6})]},
        "Chạy bằng W:\\PhotoPrism-Cloud\\scripts\\verify-signup.ps1 gọi HTTPS công khai, ngày 24/12/2026, commit 5803dd9.",
    ], GREEN, GREEN_BG, RGBColor(0xA7, 0xF3, 0xD0), 1.50),
    ("Ý nghĩa", [
        "Không cần tạo tài khoản thủ công bằng CLI myphotox users add như Phase A.",
        "User mới lập tức đăng nhập, xem thư viện ảnh và dữ liệu được ghi đúng vào PostgreSQL.",
    ], BLUE, RGBColor(0xEF, 0xF6, 0xFF), RGBColor(0xBF, 0xDB, 0xFE), 1.62),
    ("Lưu ý vận hành", [
        "Chỉ bật PHOTOPRISM_SIGNUP trong đợt demo; sau khi chấm đặt lại false (hoặc cấu hình public) để khóa đăng ký công khai.",
        "Tài khoản mới có role admin (quyền thư viện của bản Lite) nhưng không phải super admin.",
    ], AMBER, AMBER_BG, RGBColor(0xFD, 0xE6, 0x8A), 1.60),
]
sy = 1.52
for t, body, accent, bg, bd, h in side_cards:
    card(s, 8.53, sy, 4.18, h, t, body, accent=accent, fill=bg, border=bd, title_color=NAVY, body_color=INK,
         title_size=11.2, body_size=8.7, pad=0.13)
    sy += h + 0.12
notes(s, "Đây là phần quan trọng nhất của Phần B: luồng tự đăng ký đã được kiểm chứng trực tiếp trên production. "
         "Sau khi bật PHOTOPRISM_SIGNUP=true, config trả signup=true, trang /library/register tải thành công. "
         "Gọi API register với dữ liệu hợp lệ trả 201; đăng nhập ngay bằng tài khoản mới trả token và xem được 3 ảnh. "
         "PostgreSQL ghi đúng user mới với role admin, super_admin=false. Các trường đặc quyền nếu cố gửi thêm đều bị bỏ qua.")

# =========================================================================
# 14 — T1–T7
# =========================================================================
s = new_slide()
header(s, "Kiểm thử chức năng T1–T7", "Cả 7 kịch bản PASS sau triển khai — có log, DB và minh chứng đối chiếu", 14)
rows14 = [
    ["Mã", "Tình huống", "Kết quả thực tế", "Minh chứng"],
    ["T1", "Mở URL công khai", "PASS — HTTP 200 → /library/login, title MyPhotoX, 16.666 bytes; TLS Let's Encrypt", "T1-T7-phaseA.txt"],
    ["T2", "Đăng ký & đăng nhập", "PASS — Phase A: demo login + 3 ảnh. Phase B: tự đăng ký 201 → login 200, role=admin, superAdmin=false, 3 ảnh, DB khớp", "T1-T7-phaseA.txt, T2-signup-flow.txt"],
    ["T3", "Thêm / sửa / xóa album", "PASS — tạo UID atqib3567cpoop6c, PUT đổi title/description, DELETE set deleted_at; GET sau xóa → 404", "T1-T7-phaseA.txt"],
    ["T4", "Khởi động lại ứng dụng", "PASS — sau restart: photos=1185, files=1192, albums=7, auth_users=4, demo=1; album T3 còn trong DB", "T1-T7-phaseA.txt"],
    ["T5", "Gọi /health", "PASS — HTTP 200 {\"status\":\"ok\",\"time\":\"2026-12-23T16:28:16Z\"}", "T1-T7-phaseA.txt"],
    ["T6", "Dữ liệu không hợp lệ", "PASS — JSON lỗi → 400; sai mật khẩu → 401; sau đó /health vẫn 200", "T1-T7-phaseA.txt"],
    ["T7", "Xem log & metric", "PASS — app log + Caddy/Loki ghi 400/401/404 (đã che token); Prometheus 3/3 target up; Grafana 11 ok", "t7-logs.txt, monitoring-check.txt"],
]
for ri in range(1, len(rows14)):
    rows14[ri][0] = dict(text=rows14[ri][0], bold=True, color=NAVY, fill=LIGHT if ri % 2 == 0 else WHITE)
    rows14[ri][1] = dict(text=rows14[ri][1], bold=True, color=NAVY, fill=LIGHT if ri % 2 == 0 else WHITE)
    rows14[ri][2] = dict(text=rows14[ri][2], color=INK, fill=LIGHT if ri % 2 == 0 else WHITE)
    rows14[ri][3] = dict(text=rows14[ri][3], color=SLATE, size=8.1, fill=LIGHT if ri % 2 == 0 else WHITE)
add_table(s, 0.62, 1.50, 12.09, 4.55, rows14, [0.52, 1.75, 7.75, 2.07], font_size=8.8, header_size=9.2,
          row_height=[0.34] + [0.58] * 7, pad=0.055)
rect(s, 0.62, 6.25, 12.09, 0.62, GREEN_BG, RGBColor(0xA7, 0xF3, 0xD0), radius=0.12)
text(s, 0.86, 6.30, 11.7, 0.5, [{"runs": [
    ("Kết luận: ", {"bold": True, "color": GREEN}),
    ("T1–T7 đều PASS trên môi trường thật; T2 được kiểm chứng bổ sung cho luồng tự đăng ký Phần B. "
     "Chi tiết từng bước và output gốc xem tại docs/test-results.md mục 2 và docs/evidence/.", {}),
], "size": 10, "color": INK}], anchor=MSO_ANCHOR.MIDDLE, margin=0.0)
notes(s, "Bảy kịch bản T1 đến T7 đều đạt. T1 mở URL công khai; T2 đăng nhập và đăng ký, được kiểm chứng lại với tài khoản tự đăng ký ở Phần B; "
         "T3 CRUD album; T4 restart ứng dụng vẫn giữ dữ liệu; T5 health check; T6 dữ liệu lỗi trả 400/401 nhưng app không sập; "
         "T7 log và metric đều quan sát được trên Loki, Prometheus và Grafana. Minh chứng nằm trong docs/evidence.")

# =========================================================================
# 15 — k6 load test & analysis
# =========================================================================
s = new_slide()
header(s, "Load test k6 & phân tích", "30 VUs / 40 giây: 810 request, 0% lỗi, p95 5,43 ms", 15)
pic_fit(s, ASSETS / "loadtest-summary.png", 0.62, 1.50, 7.35, 2.92, border=LINE)
card(s, 0.62, 4.56, 7.35, 2.22, "Phân tích & hạn chế",
     [{"runs": [("Kết quả: ", {"bold": True, "color": NAVY}), ("30 VUs đồng thời, p95 chỉ 5,43 ms (thấp hơn ngưỡng 500 ms ~92 lần), 810/810 check đạt, 0% lỗi HTTP; CPU node tối đa 7,61% → cấu hình 2 vCPU / 4 GB còn nhiều dư địa.", {})]},
      {"runs": [("Hạn chế: ", {"bold": True, "color": AMBER}), ("kịch bản mới phủ endpoint đọc công khai (/health, /, /api/v1/status), chưa gồm đăng nhập, upload ảnh, CRUD album hay tìm kiếm dữ liệu lớn.", {})]},
      {"runs": [("Hướng phát triển: ", {"bold": True, "color": NAVY}), ("bổ sung kịch bản có xác thực, upload ảnh; theo dõi latency PostgreSQL và bộ nhớ tiến trình Go/vips khi dữ liệu tăng.", {})]}],
     accent=BLUE, title_size=11.8, body_size=9.4, pad=0.15)
k6_stats = [("810", "request • 19,9 req/s"), ("810/810", "check đạt • 0 failed"),
            ("0,00%", "tỷ lệ lỗi HTTP"), ("5,43 ms", "p95 (ngưỡng 500 ms)"),
            ("1,81 ms", "avg • max 16,57 ms"), ("7,61%", "CPU node max quanh test")]
for i, (val, lab) in enumerate(k6_stats):
    col, row = i % 2, i // 2
    x = 8.20 + col * (2.20 + 0.15)
    y = 1.50 + row * (0.95 + 0.11)
    rect(s, x, y, 2.20, 0.95, WHITE, BORDER, radius=0.08)
    rect(s, x, y, 0.05, 0.95, CYAN if row == 0 else (GREEN if row == 1 else BLUE), radius=0.5)
    text(s, x + 0.15, y + 0.09, 2.0, 0.4, [{"text": val, "size": 20, "bold": True, "color": NAVY, "font": FONT_HEAD}], margin=0.0)
    text(s, x + 0.15, y + 0.53, 2.0, 0.32, [{"text": lab, "size": 8.4, "color": MUTED}], margin=0.0)
card(s, 8.20, 4.68, 4.51, 2.10, "Kịch bản scripts/k6.js",
     [{"runs": [("Stage: ", {"bold": True, "color": NAVY}), ("10 s → 10 VUs • 20 s → 30 VUs • 10 s → 0 VUs (40 s)", {})]},
      {"runs": [("Mỗi vòng: ", {"bold": True, "color": NAVY}), ("/health; mỗi 5 vòng /; mỗi 10 vòng /api/v1/status", {})]},
      "Nghỉ 1 s giữa các vòng • thresholds: http_req_failed < 1%, p95 < 500 ms",
      "Kết quả chi tiết: docs/evidence/k6-loadtest.txt + load-metrics.txt"],
     accent=GREEN, title_size=11.4, body_size=9.3, pad=0.14)
notes(s, "Load test dùng k6 với 30 virtual users trong 40 giây, tổng cộng 810 request. Toàn bộ 810 check đều đạt, không có lỗi HTTP, "
         "p95 chỉ 5,43 ms và trung bình 1,81 ms. Trong lúc test, CPU node tối đa 7,61%, cho thấy cấu hình hiện tại còn nhiều dư địa. "
         "Hạn chế là kịch bản mới chỉ gọi các endpoint đọc công khai, chưa có đăng nhập, upload hay tìm kiếm; nhóm đã ghi rõ hướng mở rộng.")

# =========================================================================
# 16 — Release v1.0 & reproducibility
# =========================================================================
s = new_slide()
header(s, "Phát hành v1.0 & tái lập", "Tag annotated v1.0 — pipeline tự build image, deploy và kiểm tra health", 16)
card(s, 0.62, 1.52, 5.94, 2.75, "Khi push tag v1.0",
     [{"runs": [("1. ", {"bold": True, "color": GREEN}), ("Frontend CI + Backend CI (go vet, go build, go test signup) chạy lại trên commit được tag.", {})]},
      {"runs": [("2. ", {"bold": True, "color": GREEN}), ("Docker CD build & push ghcr.io/quanq026/myphotox:v1.0 (kèm :latest, :sha-846c014).", {})]},
      {"runs": [("3. ", {"bold": True, "color": GREEN}), ("Deploy Azure VM: azure/login@v2 → az vm run-command (POSIX sh) → pull :v1.0 → retag :latest → recreate myphotox → DEPLOY_OK.", {})]},
      {"runs": [("4. ", {"bold": True, "color": GREEN}), ("Verify: /health 200 + version /api/v1/config = commit được tag (run 51405559816, 4/4 job).", {})]}],
     accent=BLUE, title_size=11.8, body_size=9.4, pad=0.15)
card(s, 6.77, 1.52, 5.94, 2.75, "Tái lập từ repo public",
     [{"runs": [("git clone https://github.com/quanq026/myphotox.git", {"font": FONT_MONO, "size": 8.8, "color": NAVY})]},
      {"runs": [("cp .env.example .env   # điền giá trị thật, không commit", {"font": FONT_MONO, "size": 8.8, "color": NAVY})]},
      {"runs": [("docker compose -f docker-compose.prod.yml up -d", {"font": FONT_MONO, "size": 8.8, "color": NAVY})]},
      "Hoặc triển khai hạ tầng lại bằng infra/main.json + cloud-init, cấu hình secret GitHub Actions và push để pipeline tự deploy."],
     accent=TEAL, title_size=11.8, body_size=9.4, pad=0.15)
rel_cards = [
    ("Minh chứng phát hành", [
        "Run 51405559816 (4/4 job), digest GHCR v1.0 sha256:4a81e5e8… và kiểm tra health ghi tại docs/evidence/release-v1.0.txt.",
        "Image :v1.0 công khai trên GHCR; VM đang chạy đúng image v1.0 (version 846c014…, signup=true).",
    ], GREEN, GREEN_BG, RGBColor(0xA7, 0xF3, 0xD0)),
    ("Kiểm tra sau deploy", [
        "GET /health → 200 {\"status\":\"ok\"}",
        "GET /api/v1/config → signup=true (khi PHOTOPRISM_SIGNUP=true)",
        "docker ps: myphotox (healthy), myphotox-postgres (healthy)",
    ], BLUE, RGBColor(0xEF, 0xF6, 0xFF), RGBColor(0xBF, 0xDB, 0xFE)),
    ("Checklist bàn giao & dọn dẹp", [
        "README đầy đủ 12 mục • báo cáo PDF 17 trang • slide 17 trang • kịch bản video 5–7 phút",
        "Sau khi chấm: chạy scripts/destroy.ps1 hoặc az group delete -n rg-myphotox-prod --yes --no-wait để xóa toàn bộ tài nguyên.",
    ], AMBER, AMBER_BG, RGBColor(0xFD, 0xE6, 0x8A)),
]
for i, (t, body, accent, bg, bd) in enumerate(rel_cards):
    card(s, 0.62 + i * (3.91 + 0.18), 4.55, 3.91, 2.24, t, body, accent=accent, fill=bg, border=bd,
         title_color=NAVY, body_color=INK, title_size=11.4, body_size=8.8, pad=0.14)
notes(s, "Bước phát hành cuối cùng là tạo tag annotated v1.0 trỏ commit 846c014 và push lên GitHub. Workflow run 51405559816 chạy lại test (4/4 job), "
         "build image tag v1.0 (digest 4a81e5e8…), đẩy lên GHCR rồi deploy bằng script POSIX sh có DEPLOY_OK và kiểm tra version qua HTTPS. "
         "Bất kỳ ai cũng có thể clone repo công khai, dùng .env.example để chạy lại bằng Docker Compose hoặc tái tạo hạ tầng bằng Bicep. "
         "Sau khi chấm, chạy scripts/destroy.ps1 để xóa resource group.")

# =========================================================================
# 17 — Conclusion / Thank you
# =========================================================================
s = new_slide(NAVY_DARK)
circle = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.8), Inches(-2.2), Inches(6.4), Inches(6.4))
circle.fill.solid(); circle.fill.fore_color.rgb = NAVY; circle.line.fill.background(); circle.shadow.inherit = False
rect(s, 0, 0, 0.10, SLIDE_H, CYAN)
text(s, 0.78, 0.58, 10.4, 0.3, [{"text": "KẾT LUẬN  •  MYPHOTOX v1.0  •  24/12/2026", "size": 11, "bold": True, "color": CYAN}], margin=0.0)
text(s, 0.74, 1.12, 11.8, 0.85, [{"text": "Cảm ơn thầy/cô và các bạn đã lắng nghe", "size": 34, "bold": True, "color": WHITE, "font": FONT_HEAD}], margin=0.0)
text(s, 0.78, 2.02, 11.6, 0.5, [{"text": "Hệ thống thật — minh chứng thật — sẵn sàng chấm điểm và dọn tài nguyên.", "size": 15, "color": PALE}], margin=0.0)
rect(s, 0.80, 2.66, 1.7, 0.06, CYAN)
concl = [
    ("Đủ đề bài + 5 điểm cộng", "10 yêu cầu bắt buộc và 5 tiêu chí điểm cộng đều ĐẠT: HTTPS, Docker, PostgreSQL 16, secret ngoài repo, monitoring, budget alert, T1–T7, backup/restore, redeploy, IaC, load test."),
    ("Phần B hoàn chỉnh", "Tự đăng ký tài khoản backend + frontend + unit test, kiểm chứng trên production; CI/CD 4 job pass; phát hành tag v1.0; tài liệu, báo cáo, slide và kịch bản video đầy đủ."),
    ("Chi phí tối ưu & minh bạch", "~$44,45/tháng nhờ PostgreSQL local; ngân sách cảnh báo $30/tháng; biết rõ hạn chế: backup cùng ổ, load test chưa phủ ghi dữ liệu, signup cần tắt sau demo."),
]
for i, (t, b) in enumerate(concl):
    y = 2.98 + i * 1.17
    rect(s, 0.78, y, 11.76, 1.02, NAVY_SOFT, RGBColor(0x1E, 0x3A, 0x5A), radius=0.08)
    rect(s, 0.78, y, 0.06, 1.02, CYAN, radius=0.5)
    text(s, 1.02, y + 0.11, 3.25, 0.34, [{"text": t, "size": 12.5, "bold": True, "color": WHITE, "font": FONT_HEAD}], margin=0.0)
    text(s, 1.02, y + 0.44, 11.2, 0.55, [{"text": b, "size": 9.8, "color": PALE}], margin=0.0)
rect(s, 0, 6.48, SLIDE_W, 1.02, RGBColor(0x0F, 0x22, 0x38))
rect(s, 0, 6.48, SLIDE_W, 0.04, CYAN)
closing = [(0.78, "ỨNG DỤNG", "https://20-24-207-66.sslip.io", 3.6),
           (4.55, "MÃ NGUỒN", "github.com/quanq026/myphotox", 3.6),
           (8.35, "PHIÊN BẢN", "v1.0 • report.pdf • slides.pptx", 3.05),
           (11.62, "CÂU HỎI", "Q & A", 1.1)]
for cx, lab, val, w in closing:
    text(s, cx, 6.68, w, 0.22, [{"text": lab, "size": 7.6, "bold": True, "color": PALE}], margin=0.0)
    text(s, cx, 6.92, w + 0.1, 0.35, [{"text": val, "size": 10.4, "bold": True, "color": WHITE}], margin=0.0)
notes(s, "Tóm lại, đồ án đã hoàn thành đầy đủ yêu cầu bắt buộc và cả 5 điểm cộng, đồng thời hoàn thiện Phần B với luồng tự đăng ký, "
         "CI/CD tự động và phát hành v1.0. Nhóm cũng ghi rõ các hạn chế và hướng phát triển. "
         "Sau khi chấm, nhóm sẽ chạy scripts/destroy.ps1 để xóa resource group. Cảm ơn thầy/cô và các bạn; nhóm sẵn sàng nhận câu hỏi.")

prs.save(str(OUT))
print("saved", OUT, "slides:", len(prs.slides))
