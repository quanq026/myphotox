"""Generate the Vietnamese PDF report for the MyPhotoX Cloud Computing project.

Run from repository root: python docs/generate_report.py
Requires: reportlab, pillow, pymupdf (only for optional page-count check).
Output: docs/report.pdf (12-18 pages, A4)
"""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    CondPageBreak,
    Frame,
    HRFlowable,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
OUT = ROOT / "report.pdf"

# ---------------------------------------------------------------------------
# Fonts (DejaVu Sans supports full Vietnamese)
# ---------------------------------------------------------------------------
import matplotlib

FONT_DIR = Path(matplotlib.__file__).resolve().parent / "mpl-data" / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DVS", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVS-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVS-Italic", str(FONT_DIR / "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DVS-BoldItalic", str(FONT_DIR / "DejaVuSans-BoldOblique.ttf")))
pdfmetrics.registerFont(TTFont("DVM", str(FONT_DIR / "DejaVuSansMono.ttf")))
pdfmetrics.registerFont(TTFont("DVM-Bold", str(FONT_DIR / "DejaVuSansMono-Bold.ttf")))
pdfmetrics.registerFontFamily("DVS", normal="DVS", bold="DVS-Bold", italic="DVS-Italic", boldItalic="DVS-BoldItalic")

# Palette
NAVY = colors.HexColor("#0f2742")
NAVY_DARK = colors.HexColor("#0b1220")
BLUE = colors.HexColor("#2563eb")
TEAL = colors.HexColor("#0e7490")
GREEN = colors.HexColor("#059669")
GREEN_BG = colors.HexColor("#ecfdf5")
AMBER = colors.HexColor("#b45309")
AMBER_BG = colors.HexColor("#fffbeb")
RED = colors.HexColor("#b91c1c")
RED_BG = colors.HexColor("#fef2f2")
SLATE = colors.HexColor("#475569")
MUTED = colors.HexColor("#64748b")
LIGHT = colors.HexColor("#f8fafc")
BORDER = colors.HexColor("#cbd5e1")
ICE = colors.HexColor("#e0f2fe")
WHITE = colors.white

PAGE_W, PAGE_H = A4
MARGIN_L = MARGIN_R = 1.8 * cm
MARGIN_T = 2.15 * cm
MARGIN_B = 1.9 * cm
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
ss = getSampleStyleSheet()
styles = {
    "Body": ParagraphStyle(
        "Body", fontName="DVS", fontSize=9.5, leading=14.2, textColor=colors.HexColor("#1f2937"),
        alignment=TA_LEFT, spaceAfter=4.5,
    ),
    "BodySmall": ParagraphStyle(
        "BodySmall", fontName="DVS", fontSize=8.5, leading=12.4, textColor=SLATE,
        alignment=TA_JUSTIFY, spaceAfter=3,
    ),
    "Bullet": ParagraphStyle(
        "Bullet", fontName="DVS", fontSize=9.35, leading=13.6, textColor=colors.HexColor("#1f2937"),
        leftIndent=11, bulletIndent=1, spaceAfter=2.6, alignment=TA_LEFT,
    ),
    "BulletSmall": ParagraphStyle(
        "BulletSmall", fontName="DVS", fontSize=8.6, leading=12.2, textColor=SLATE,
        leftIndent=11, bulletIndent=1, spaceAfter=1.8, alignment=TA_LEFT,
    ),
    "H1": ParagraphStyle(
        "H1", fontName="DVS-Bold", fontSize=15.5, leading=19.5, textColor=NAVY,
        spaceBefore=2, spaceAfter=3, keepWithNext=True,
    ),
    "H2": ParagraphStyle(
        "H2", fontName="DVS-Bold", fontSize=11.2, leading=15, textColor=TEAL,
        spaceBefore=7, spaceAfter=2.5, keepWithNext=False,
    ),
    "H3": ParagraphStyle(
        "H3", fontName="DVS-Bold", fontSize=9.8, leading=13.5, textColor=NAVY,
        spaceBefore=4, spaceAfter=1.5, keepWithNext=True,
    ),
    "Caption": ParagraphStyle(
        "Caption", fontName="DVS-Italic", fontSize=8.0, leading=11.2, textColor=MUTED,
        alignment=TA_CENTER, spaceBefore=2, spaceAfter=6,
    ),
    "TableCell": ParagraphStyle(
        "TableCell", fontName="DVS", fontSize=8.1, leading=11.0, textColor=colors.HexColor("#1f2937"),
    ),
    "TableCellBold": ParagraphStyle(
        "TableCellBold", fontName="DVS-Bold", fontSize=8.1, leading=11.0, textColor=NAVY,
    ),
    "TableHead": ParagraphStyle(
        "TableHead", fontName="DVS-Bold", fontSize=8.2, leading=11.0, textColor=WHITE,
    ),
    "CalloutTitle": ParagraphStyle(
        "CalloutTitle", fontName="DVS-Bold", fontSize=9.1, leading=12.5, textColor=NAVY, spaceAfter=2,
    ),
    "CalloutBody": ParagraphStyle(
        "CalloutBody", fontName="DVS", fontSize=8.7, leading=12.6, textColor=colors.HexColor("#1f2937"),
    ),
    "Code": ParagraphStyle(
        "Code", fontName="DVM", fontSize=7.7, leading=11.0, textColor=colors.HexColor("#0f172a"),
        backColor=colors.HexColor("#f1f5f9"), borderColor=BORDER, borderWidth=0.5, borderPadding=5,
        leftIndent=0, rightIndent=0, spaceBefore=2, spaceAfter=6,
    ),
    "TOCH1": ParagraphStyle(
        "TOCH1", fontName="DVS-Bold", fontSize=10.3, leading=17, textColor=NAVY, spaceBefore=2,
    ),
    "TOCSub": ParagraphStyle(
        "TOCSub", fontName="DVS", fontSize=9.0, leading=14, textColor=SLATE, leftIndent=14,
    ),
    "CoverTitle": ParagraphStyle("CoverTitle", fontName="DVS-Bold", fontSize=44, leading=50, textColor=WHITE),
    "CoverSub": ParagraphStyle("CoverSub", fontName="DVS-Bold", fontSize=17, leading=23, textColor=WHITE),
    "CoverText": ParagraphStyle("CoverText", fontName="DVS", fontSize=10, leading=15, textColor=colors.HexColor("#cbd5e1")),
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def P(text, style="Body"):
    return Paragraph(text, styles[style])


def p_esc(text):
    return escape(text)


def H1(text, toc=True, key=None):
    p = Paragraph(text, styles["H1"])
    p._toc = toc
    p._key = key or text
    return p


def H2(text, toc=False, key=None):
    p = Paragraph(text, styles["H2"])
    p._toc = toc
    p._key = key or text
    return p


def bullet(text, small=False):
    return Paragraph(text, styles["BulletSmall" if small else "Bullet"], bulletText="•")


def rule(color=BLUE, width=1.2, space_before=0, space_after=5):
    return HRFlowable(width="100%", thickness=width, color=color, spaceBefore=space_before, spaceAfter=space_after)


def cell(text, bold=False):
    if isinstance(text, Paragraph):
        return text
    return Paragraph(str(text), styles["TableCellBold" if bold else "TableCell"])


def make_table(rows, col_widths, header=True, align_center=None, font_size=None, zebra=True, padding=4.2):
    """rows: list of list[str | Paragraph]; widths in cm numbers."""
    data = []
    for r_idx, row in enumerate(rows):
        out_row = []
        for c_idx, val in enumerate(row):
            if isinstance(val, Paragraph):
                out_row.append(val)
            else:
                if header and r_idx == 0:
                    out_row.append(Paragraph(str(val), styles["TableHead"]))
                else:
                    out_row.append(cell(val))
        data.append(out_row)

    tbl = Table(data, colWidths=[w * cm for w in col_widths], repeatRows=1 if header else 0)
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), padding),
        ("TOPPADDING", (0, 0), (-1, -1), padding - 0.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding - 0.4),
        ("LINEBELOW", (0, 0), (-1, -1), 0.35, colors.HexColor("#e2e8f0")),
    ]
    if header:
        cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, NAVY),
        ]
        if zebra:
            for i in range(1, len(data)):
                if i % 2 == 0:
                    cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    else:
        if zebra:
            for i in range(len(data)):
                if i % 2 == 1:
                    cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    if align_center:
        for col in align_center:
            cmds.append(("ALIGN", (col, 0), (col, -1), "CENTER"))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def callout(title, body, bg=GREEN_BG, border=GREEN, title_color=NAVY):
    tstyle = ParagraphStyle("ct", parent=styles["CalloutTitle"], textColor=title_color)
    inner = [Paragraph(title, tstyle), Paragraph(body, styles["CalloutBody"])] if title else [Paragraph(body, styles["CalloutBody"])]
    tbl = Table([[inner]], colWidths=[CONTENT_W])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.8, border),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return tbl


def img_flow(path, width_cm, caption=None):
    p = Path(path)
    with PILImage.open(p) as im:
        w, h = im.size
    width = width_cm * cm
    height = width * h / w
    out = [Image(str(p), width=width, height=height)]
    if caption:
        out.append(P(caption, "Caption"))
    return out


def kpi_cards(items, cols=4):
    """items: list of (value, label)."""
    cells = []
    for val, label in items[:cols]:
        inner = [
            Paragraph(f"<font color='#0f2742' size='16'><b>{val}</b></font>", styles["CalloutBody"]),
            Paragraph(f"<font color='#64748b' size='7.6'>{label}</font>", styles["CalloutBody"]),
        ]
        cells.append(inner)
    while len(cells) < cols:
        cells.append([""])
    tbl = Table([cells], colWidths=[CONTENT_W / cols] * cols)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.6, colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]
    tbl.setStyle(TableStyle(cmds))
    return tbl


# ---------------------------------------------------------------------------
# Page decorations
# ---------------------------------------------------------------------------
def draw_cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY_DARK)
    canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    # Decorative shapes
    canvas.setFillColor(colors.HexColor("#0e2a47"))
    canvas.circle(PAGE_W - 1.2 * cm, PAGE_H - 2.4 * cm, 5.2 * cm, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#123a5a"))
    canvas.circle(PAGE_W - 5.5 * cm, PAGE_H - 7.5 * cm, 2.6 * cm, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#0e7490"))
    canvas.rect(0, 0, 0.55 * cm, PAGE_H, stroke=0, fill=1)

    left = 1.8 * cm
    # Eyebrow
    canvas.setFillColor(colors.HexColor("#67e8f9"))
    canvas.setFont("DVS-Bold", 9.2)
    canvas.drawString(left, PAGE_H - 2.15 * cm, "BÁO CÁO ĐỒ ÁN  •  CLOUD COMPUTING  •  12/2026")

    # Title
    canvas.setFillColor(WHITE)
    canvas.setFont("DVS-Bold", 44)
    canvas.drawString(left - 0.08 * cm, PAGE_H - 5.55 * cm, "MyPhotoX")

    canvas.setFillColor(colors.HexColor("#e2e8f0"))
    canvas.setFont("DVS-Bold", 17)
    canvas.drawString(left, PAGE_H - 7.25 * cm, "Triển khai ứng dụng quản lý ảnh & video cá nhân")
    canvas.drawString(left, PAGE_H - 8.2 * cm, "trên nền tảng Microsoft Azure")

    # Accent line
    canvas.setFillColor(colors.HexColor("#22d3ee"))
    canvas.rect(left, PAGE_H - 8.85 * cm, 4.6 * cm, 0.12 * cm, stroke=0, fill=1)

    # Intro
    canvas.setFillColor(colors.HexColor("#cbd5e1"))
    canvas.setFont("DVS", 10.4)
    intro = [
        "Bản rút gọn PhotoPrism (Lite fork) đóng gói Docker, lưu trữ PostgreSQL 16,",
        "HTTPS Let's Encrypt, giám sát Prometheus/Grafana/Loki, backup/restore kiểm chứng,",
        "CI/CD GitHub Actions tự động deploy và luồng tự đăng ký tài khoản (Phần B).",
    ]
    for i, line in enumerate(intro):
        canvas.drawString(left, PAGE_H - 9.75 * cm - i * 0.52 * cm, line)

    # Metric cards
    cards = [
        ("HTTPS", "Let's Encrypt TLS\n20-24-207-66.sslip.io"),
        ("Docker", "Alpine 3.23 • ~490 MB\nPostgreSQL 16 local"),
        ("CI/CD", "4/4 job PASS\nGHCR :v1.0 • deploy Azure"),
        ("k6", "810/810 check đạt\np95 = 5,43 ms"),
    ]
    cw, ch, gap, top = 4.05 * cm, 2.5 * cm, 0.45 * cm, PAGE_H - 15.15 * cm
    for i, (head, detail) in enumerate(cards):
        x = left + i * (cw + gap)
        y = top - ch
        canvas.setFillColor(colors.HexColor("#132a45"))
        canvas.roundRect(x, y, cw, ch, 0.22 * cm, stroke=0, fill=1)
        canvas.setFillColor(colors.HexColor("#22d3ee"))
        canvas.rect(x, y + ch - 0.10 * cm, cw, 0.10 * cm, stroke=0, fill=1)
        canvas.setFillColor(WHITE)
        canvas.setFont("DVS-Bold", 12.6)
        canvas.drawString(x + 0.32 * cm, y + ch - 0.82 * cm, head)
        canvas.setFillColor(colors.HexColor("#cbd5e1"))
        canvas.setFont("DVS", 7.6)
        for j, dl in enumerate(detail.split("\n")):
            canvas.drawString(x + 0.32 * cm, y + ch - 1.38 * cm - j * 0.38 * cm, dl)

    # Bottom info band
    canvas.setFillColor(colors.HexColor("#0f2238"))
    canvas.rect(0, 0, PAGE_W, 4.05 * cm, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#22d3ee"))
    canvas.rect(0, 4.05 * cm, PAGE_W, 0.05 * cm, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#94a3b8"))
    canvas.setFont("DVS", 7.8)
    canvas.drawString(left, 2.95 * cm, "THÀNH VIÊN THỰC HIỆN")
    canvas.drawString(left + 5.5 * cm, 2.95 * cm, "ỨNG DỤNG CÔNG KHAI")
    canvas.drawString(left + 11.4 * cm, 2.95 * cm, "MÃ NGUỒN")
    canvas.setFillColor(WHITE)
    canvas.setFont("DVS-Bold", 8.7)
    canvas.drawString(left, 2.35 * cm, "Trần Quân (quanq026)")
    canvas.drawString(left + 5.5 * cm, 2.35 * cm, "https://20-24-207-66.sslip.io")
    canvas.drawString(left + 11.4 * cm, 2.35 * cm, "github.com/quanq026/myphotox")
    canvas.setFillColor(colors.HexColor("#94a3b8"))
    canvas.setFont("DVS", 7.4)
    canvas.drawString(left, 1.65 * cm, "Học phần: Điện toán đám mây  •  Giảng viên hướng dẫn: ......................................")
    canvas.drawString(left, 1.12 * cm, "Ngày hoàn thành: 24/12/2026  •  Tài liệu: README.md, docs/test-results.md, docs/contributions.md, report.pdf, slides.pptx, video-script.md")
    canvas.restoreState()


def _draw_header_footer(canvas, doc, cover=False):
    canvas.saveState()
    if not cover:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN_L, PAGE_H - 1.55 * cm, PAGE_W - MARGIN_R, PAGE_H - 1.55 * cm)
        canvas.setFillColor(MUTED)
        canvas.setFont("DVS", 7.6)
        canvas.drawString(MARGIN_L, PAGE_H - 1.26 * cm, "MyPhotoX — Báo cáo đồ án Cloud Computing")
        canvas.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 1.26 * cm, "Microsoft Azure  •  Docker  •  PostgreSQL 16  •  CI/CD")
        # Footer
        canvas.line(MARGIN_L, 1.38 * cm, PAGE_W - MARGIN_R, 1.38 * cm)
        canvas.setFont("DVS", 7.4)
        canvas.drawString(MARGIN_L, 0.98 * cm, "Trần Quân (quanq026)  •  MyPhotoX  •  24/12/2026")
        canvas.setFont("DVS-Bold", 7.8)
        canvas.setFillColor(NAVY)
        canvas.drawRightString(PAGE_W - MARGIN_R, 0.98 * cm, f"Trang {canvas.getPageNumber()}")
    canvas.restoreState()


def on_cover(canvas, doc):
    draw_cover(canvas, doc)


def on_normal(canvas, doc):
    _draw_header_footer(canvas, doc, cover=False)


# ---------------------------------------------------------------------------
# Doc template with TOC
# ---------------------------------------------------------------------------
class ReportDoc(BaseDocTemplate):
    def __init__(self, filename, **kw):
        super().__init__(filename, **kw)
        self.toc_entries = []

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and getattr(flowable, "_toc", False):
            text = flowable.getPlainText()
            self.toc_entries.append((0, text, self.page))
            self.notify("TOCEntry", (0, text, self.page))


def build_report():
    cover_frame = Frame(MARGIN_L, MARGIN_B, CONTENT_W, PAGE_H - MARGIN_T - MARGIN_B, id="cover", showBoundary=0)
    normal_frame = Frame(MARGIN_L, MARGIN_B, CONTENT_W, PAGE_H - MARGIN_T - MARGIN_B, id="normal", showBoundary=0)

    doc = ReportDoc(
        str(OUT),
        pagesize=A4,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title="MyPhotoX — Báo cáo đồ án Cloud Computing",
        author="Trần Quân (quanq026)",
        subject="Triển khai ứng dụng quản lý ảnh MyPhotoX trên Microsoft Azure",
    )
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], onPage=on_cover),
        PageTemplate(id="normal", frames=[normal_frame], onPage=on_normal),
    ])

    story = []
    # ----- Cover -----
    story.append(Spacer(1, 1))
    story.append(NextPageTemplate("normal"))
    story.append(PageBreak())

    # ----- TOC page -----
    story.append(P("Mục lục", "H1"))
    story.append(rule(BLUE, 1.3, 0, 8))
    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [
        ParagraphStyle(
            "TOCLevel0", fontName="DVS", fontSize=10.2, leading=18.5, textColor=colors.HexColor("#1f2937"),
            leftIndent=0, firstLineIndent=0, spaceBefore=2,
        )
    ]
    story.append(toc)
    story.append(Spacer(1, 10))
    story.append(callout(
        "Cách đọc báo cáo",
        "Báo cáo gồm 11 mục: mục 1 tóm tắt đề bài & phạm vi; mục 2–5 trình bày kiến trúc, hạ tầng Azure, "
        "PostgreSQL/backup và bảo mật; mục 6–7 trình bày giám sát, chi phí, CI/CD và kiểm thử tự động; "
        "mục 8 mô tả Phần B (self-registration); mục 9 tổng hợp kết quả T1–T7, restore, load test; "
        "mục 10–11 là đánh giá, hạn chế, tài liệu tham khảo và phụ lục minh chứng.",
        bg=colors.HexColor("#eff6ff"), border=BLUE,
    ))
    story.append(Spacer(1, 8))
    story.append(callout(
        "Phạm vi & tính trung thực của số liệu",
        "Mọi số liệu trong báo cáo được trích từ log, file evidence và GitHub Actions run thực tế ngày 23–24/12/2026. "
        "Các giá trị nhạy cảm (mật khẩu, token, connection string đầy đủ, khóa riêng) đã được che hoặc không đưa vào báo cáo.",
        bg=GREEN_BG, border=GREEN,
    ))
    story.append(PageBreak())

    # =====================================================================
    # 1. Tóm tắt đề tài
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("1. Tóm tắt đề tài & phạm vi thực hiện"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(P(
        "MyPhotoX là bản rút gọn (Lite fork) của PhotoPrism, được nhóm đóng gói thành ứng dụng web quản lý thư viện ảnh và video cá nhân: "
        "tải ảnh lên, xem ảnh/phim, tổ chức album, thư mục, yêu thích, chia sẻ liên kết ẩn danh, tìm kiếm, xuất ZIP và giao diện tiếng Anh/tiếng Việt. "
        "Toàn bộ hệ thống được triển khai trên Microsoft Azure (region East Asia), truy cập công khai qua HTTPS tại "
        "<b>https://20-24-207-66.sslip.io/</b>; mã nguồn công khai tại <b>https://github.com/quanq026/myphotox</b>."
    ))
    story.append(P(
        "Báo cáo hoàn thiện cả <b>Phần A</b> (hạ tầng Azure, PostgreSQL 16, HTTPS, giám sát, backup/restore, IaC, kiểm thử T1–T7, load test) "
        "và <b>Phần B</b> (luồng tự đăng ký/demo, .env.example, docker-compose.prod.yml, CI/CD có go test + tự động deploy, tag v1.0, tài liệu/slide/video). "
        "Kiến trúc chọn VM Linux đơn lẻ chạy Docker thay vì các dịch vụ managed đắt tiền, nhờ đó vẫn đáp ứng đầy đủ yêu cầu kỹ thuật với chi phí ước tính khoảng <b>44,45 USD/tháng</b>."
    ))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("1.1. Thông tin dự án"))
    story.append(make_table([
        ["Hạng mục", "Giá trị"],
        ["Tên ứng dụng", "MyPhotoX — PhotoPrism Lite fork (Go 1.27.5 + Vue 3/Vuetify 4)"],
        ["URL công khai", "https://20-24-207-66.sslip.io/  (health: /health; API status: /api/v1/status)"],
        ["Grafana", "https://grafana.20-24-207-66.sslip.io/  (Caddy basic auth + tài khoản Grafana)"],
        ["Mã nguồn / image", "github.com/quanq026/myphotox  •  ghcr.io/quanq026/myphotox:v1.0 (và latest, sha-*)"],
        ["Hạ tầng", "Azure VM vm-myphotox — Standard_B2als_v2 (2 vCPU, 4 GB RAM), 30 GB SSD, IP tĩnh 20.24.207.66"],
        ["Cơ sở dữ liệu", "PostgreSQL 16 container myphotox-postgres (bind 127.0.0.1:5432, volume /opt/myphotox/postgres)"],
        ["Thành viên thực hiện", "Trần Quân (GitHub: quanq026, email: quantran2k6@gmail.com) — 100% khối lượng ghi nhận"],
    ], [3.4, 14.0]))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("1.2. Đối chiếu yêu cầu đề bài & điểm cộng"))
    rows = [
        ["Yêu cầu / tiêu chí", "Trạng thái", "Minh chứng chính"],
        ["URL công khai HTTPS + đóng gói Docker", "ĐẠT", "https://20-24-207-66.sslip.io (Let's Encrypt); Dockerfile 3 stage Alpine 3.23, image GHCR :v1.0"],
        ["CSDL PostgreSQL/MySQL/MongoDB hoặc managed (không SQLite production)", "ĐẠT", "PostgreSQL 16 container myphotox-postgres, volume /opt/myphotox/postgres"],
        ["Secret qua biến môi trường, không đưa lên Git", "ĐẠT", ".env.example chỉ giá trị mẫu; .env/db.env trên VM chmod 600; .dockerignore/.gitignore"],
        ["Log + metric + cảnh báo ngân sách / ước tính chi phí", "ĐẠT", "Loki/Promtail + Caddy log; Prometheus/node-exporter/cAdvisor/Grafana; Azure Monitor; Budget $30 alert 50/80/100%; ước tính $44,45/tháng"],
        ["Kiểm thử T1–T7, backup/restore, redeploy, dọn tài nguyên", "ĐẠT", "T1–T7 PASS; dump 395 KB restore khớp 4 bảng; deploy thực tế run 51403847456 (main) & 51405559816 (tag v1.0); scripts/destroy.ps1 sẵn sàng"],
        ["Điểm cộng: CI/CD (+0,5)", "ĐẠT", "4 job: Frontend CI, Backend CI (go test), Docker CD GHCR, Deploy Azure VM"],
        ["Điểm cộng: HTTPS + domain (+0,25) & backup/restore (+0,25)", "ĐẠT", "CN=20-24-207-66.sslip.io, HTTP 308 → HTTPS; restore_test.sh khớp photos 1185, albums 7, files 1192, auth_users 4"],
        ["Điểm cộng: IaC (+0,5) & load test + phân tích (+0,25)", "ĐẠT", "infra/main.bicep + main.json (bicep build/validate OK); k6 30 VUs/40 s: 810/810 check, 0% lỗi, p95 5,43 ms, CPU max 7,61%"],
    ]
    tbl = make_table(rows, [6.2, 2.2, 9.0])
    style_cmds = []
    for i in range(1, len(rows)):
        style_cmds.append(("TEXTCOLOR", (1, i), (1, i), GREEN))
    tbl.setStyle(TableStyle(style_cmds))
    story.append(tbl)
    story.append(Spacer(1, 12))

    # =====================================================================
    # 2. Kiến trúc
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("2. Kiến trúc hệ thống & lựa chọn công nghệ"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(P(
        "Hệ thống đi theo mô hình một máy chủ ảo (single VM) chạy Docker Engine, bên trong gồm các container tách biệt trách nhiệm: "
        "reverse proxy TLS (Caddy), ứng dụng MyPhotoX, cơ sở dữ liệu PostgreSQL 16 và bộ giám sát (Prometheus, node-exporter, cAdvisor, Grafana, Loki, Promtail). "
        "Toàn bộ tài nguyên Azure được mô tả bằng Bicep; CI/CD do GitHub Actions đảm nhiệm."
    ))
    story.extend(img_flow(ROOT / "architecture.png", 17.3, "Hình 1. Sơ đồ kiến trúc triển khai MyPhotoX trên Microsoft Azure (region eastasia)."))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("2.1. Luồng xử lý chính"))
    story.append(bullet("<b>Người dùng → Caddy (443/80):</b> Caddy tự động xin/gia hạn chứng chỉ Let's Encrypt cho domain 20-24-207-66.sslip.io và grafana.20-24-207-66.sslip.io, chuyển HTTP → HTTPS (308) và bảo vệ Grafana bằng basic auth."))
    story.append(bullet("<b>Caddy → myphotox (127.0.0.1:2342):</b> ứng dụng Go + Vue phục vụ giao diện, API REST /api/v1/*, endpoint /health và /api/v1/status; container chỉ publish ra loopback của VM, không lộ trực tiếp ra Internet."))
    story.append(bullet("<b>myphotox → PostgreSQL 16 (postgres:5432):</b> kết nối qua mạng nội bộ Docker, DSN lấy từ biến môi trường; PostgreSQL bind 127.0.0.1:5432 trên VM và không mở trong NSG."))
    story.append(bullet("<b>Giám sát:</b> Prometheus scrape node-exporter, cAdvisor và app; Loki + Promtail thu log container và access log Caddy; Grafana hiển thị 3 dashboard có sẵn. Azure Monitor thu platform metrics; Azure Budget gửi cảnh báo ngân sách."))
    story.append(bullet("<b>CI/CD:</b> Push main / tag v* → GitHub Actions chạy test frontend + backend (gồm go test) → build/push image GHCR → dùng az vm run-command pull image và recreate container → kiểm tra HTTPS /health."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("2.2. Công nghệ sử dụng & lý do chọn"))
    story.append(make_table([
        ["Lớp", "Công nghệ / dịch vụ", "Lý do & ghi chú"],
        ["Frontend", "Vue 3, Vuetify 4, Vite 8, vue-gettext (en/vi), service worker", "Có sẵn trong PhotoPrism; build tĩnh, precompress gzip/zstd; hỗ trợ tiếng Việt"],
        ["Backend", "Go 1.27.5, Gin, GORM, libvips, FFmpeg", "Hiệu năng cao, binary tĩnh động CGO; bản Lite bỏ TensorFlow để giảm RAM/disk"],
        ["Cơ sở dữ liệu", "PostgreSQL 16 (container postgres:16-alpine)", "Đúng yêu cầu đề bài (không dùng SQLite production); chi phí 0 USD phụ trội, dữ liệu bền vững trên volume"],
        ["Đóng gói", "Docker multi-stage: node:24-alpine → golang:1.27-alpine → alpine:3.23", "Image Lite ~490 MB, không chứa secret, build tái lập; healthcheck /api/v1/status"],
        ["Cloud", "Microsoft Azure: Resource Group, VNet/NSG, Public IP Standard Static, VM Standard_B2als_v2, Azure Monitor, Budget", "Azure for Students credit; East Asia gần Việt Nam; B2als_v2 đủ cho 1.185 ảnh và còn nhiều dư địa CPU/RAM"],
        ["TLS / Domain", "Caddy 2 + Let's Encrypt + sslip.io", "Tự động cấp/gia hạn cert, cấu hình ngắn gọn; sslip.io trỏ theo IP tĩnh không cần mua domain"],
        ["Giám sát", "Prometheus, node-exporter, cAdvisor, Grafana 11, Loki, Promtail", "Đo CPU/RAM/disk/network, log tập trung, dashboard sẵn có; miễn phí chạy cùng VM"],
        ["CI/CD", "GitHub Actions + GHCR + azure/login@v2 + az vm run-command", "Tự động hóa test/build/deploy; không cần mở SSH 22 cho runner GitHub"],
        ["Kiểm thử", "Go testing, Vitest/TestCafe, k6", "Unit test signup/config/form/API; XSS scan; load test 30 VUs"],
    ], [2.5, 5.2, 9.7]))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 3. Hạ tầng Azure & IaC
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("3. Hạ tầng Azure & Infrastructure as Code"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(P(
        "Hạ tầng production nằm trong resource group <b>rg-myphotox-prod</b> tại region <b>eastasia</b>, gồm một VM Ubuntu 24.04 và các thành phần mạng đi kèm. "
        "Thay vì dùng Azure Database for PostgreSQL Flexible Server (tốn thêm khoảng 25,68 USD/tháng), nhóm chạy PostgreSQL 16 ngay trên VM dưới dạng container có volume riêng. "
        "Lựa chọn này vẫn đáp ứng yêu cầu “PostgreSQL/MySQL/MongoDB hoặc managed DB”, đồng thời giảm chi phí và gom toàn bộ hệ thống vào một nơi dễ sao lưu."
    ))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("3.1. Tài nguyên thực tế"))
    story.append(make_table([
        ["Tài nguyên", "Cấu hình / giá trị"],
        ["Resource group / region", "rg-myphotox-prod / eastasia"],
        ["VM", "vm-myphotox — Standard_B2als_v2 (2 vCPU, 4 GB RAM), Ubuntu 24.04 LTS, OS disk StandardSSD_LRS 30 GB"],
        ["Public IP", "vm-myphotoxPublicIP — Standard, Static, 20.24.207.66; DNS label myphotox-quanq026 (FQDN myphotox-quanq026.eastasia.cloudapp.azure.com)"],
        ["Mạng", "VNet vm-myphotoxVNET (10.0.0.0/16), subnet default, NIC vm-myphotoxVMNic"],
        ["Network Security Group", "vm-myphotoxNSG: vào 22 chỉ từ IP quản trị /32 (SSH), vào 80/443 từ Internet; PostgreSQL 5432 không mở"],
        ["Container ứng dụng", "myphotox (ghcr.io/quanq026/myphotox), bind 127.0.0.1:2342, healthcheck /api/v1/status, log rotate 10 MB × 3"],
        ["Container CSDL", "myphotox-postgres (postgres:16), bind 127.0.0.1:5432, volume ./postgres, healthcheck pg_isready"],
        ["Reverse proxy", "caddy (Caddy 2): 80/443, Let's Encrypt, reverse_proxy tới app :2342 và Grafana :3000"],
        ["Giám sát", "prometheus :9090, node-exporter :9100, cadvisor :8080, grafana :3000, loki :3100, promtail"],
    ], [4.1, 13.3]))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("3.2. Infrastructure as Code (Bicep)"))
    story.append(P(
        "Mã nguồn IaC được lưu trong thư mục <b>infra/</b> của repo, đã loại bỏ mọi thông tin nhạy cảm (chỉ còn tham số mẫu):"
    ))
    story.append(make_table([
        ["Tệp", "Vai trò"],
        ["infra/main.bicep", "Khai báo VNet/Subnet, NSG, Public IP Standard Static, NIC, VM Ubuntu 24.04 Standard_B2als_v2, gắn cloud-init"],
        ["infra/cloud-init.yaml", "Cài Docker Engine, bật dịch vụ, thêm azureuser vào nhóm docker, tạo các thư mục /opt/myphotox/{originals,import,storage,caddy,monitoring}"],
        ["infra/main.json", "Template ARM biên dịch từ main.bicep bằng az bicep build (Bicep CLI 0.50.24), dùng trực tiếp khi deploy"],
        ["infra/main.parameters.example.json", "Tham số mẫu: location eastasia, sshPublicKey thay thế, sshAllowedIp 203.0.113.10, dnsNameLabel"],
    ], [4.8, 12.6]))
    story.append(Spacer(1, 2))
    story.append(P("Kiểm tra và triển khai lại hạ tầng từ template (truyền khóa công khai và IP quản trị thật khi chạy):", "Body"))
    story.append(Preformatted(
        "az bicep build --file infra/main.bicep --outfile infra/main.json\n"
        "az group create --name rg-myphotox-prod --location eastasia\n"
        "az deployment group create -g rg-myphotox-prod --template-file infra/main.json \\\n"
        "  --parameters @infra/main.parameters.example.json \\\n"
        "  --parameters sshPublicKey=\"$(cat ~/.ssh/id_ed25519.pub)\" sshAllowedIp=\"$(curl -s https://api.ipify.org)\"\n"
        "az deployment group validate -g rg-myphotox-prod --template-file infra/main.json \\\n"
        "  --parameters @infra/main.parameters.example.json   # expected: provisioningState = Succeeded",
        styles["Code"],
    ))
    story.append(callout(
        "Ghi chú tái tạo & dọn dẹp",
        "Template Bicep đã được biên dịch hợp lệ và validate thành công với tham số mẫu. Khi hết thời gian chấm, xóa toàn bộ resource group bằng "
        "<b>scripts/destroy.ps1</b> hoặc <b>az group delete --name rg-myphotox-prod --yes --no-wait</b> để dừng phát sinh chi phí VM, disk, IP tĩnh.",
        bg=AMBER_BG, border=AMBER,
    ))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 4. PostgreSQL & backup
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("4. Cơ sở dữ liệu PostgreSQL 16, backup & khôi phục"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(P(
        "Production bắt buộc dùng PostgreSQL (không dùng SQLite). Nhóm đã chuyển từ Azure Database for PostgreSQL managed sang container <b>myphotox-postgres</b> "
        "dùng image <b>postgres:16</b> (hoặc postgres:16-alpine trong docker-compose.prod.yml). Dữ liệu nằm trong volume <b>/opt/myphotox/postgres</b> trên OS disk 30 GB của VM, "
        "chỉ bind ra <b>127.0.0.1:5432</b> và ứng dụng kết nối qua Docker network nội bộ với host <b>postgres</b>."
    ))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("4.1. Cấu hình & migration dữ liệu"))
    story.append(bullet("<b>Database:</b> myphotox; user ứng dụng: myphotoxadmin; mật khẩu lưu trong /opt/myphotox/db.env (chmod 600), không có trong repo."))
    story.append(bullet("<b>Biến môi trường ứng dụng:</b> PHOTOPRISM_DATABASE_DRIVER=postgres; PHOTOPRISM_DATABASE_DSN=\"host=postgres port=5432 user=... password=*** dbname=myphotox sslmode=disable connect_timeout=15\"."))
    story.append(bullet("<b>Migration từ Azure managed:</b> dump định dạng custom được restore vào container local; đối chiếu row count khớp photos=1185, files=1192, albums=6, auth_users=4 trước khi bật lại ứng dụng."))
    story.append(bullet("<b>Index dữ liệu mẫu:</b> 1.716 file (1.701 cập nhật trong 7 phút 15 giây; tổng index 7 phút 16 giây) → photos=1185, files=1192. Sau kiểm thử T3, albums tăng lên 7."))
    story.append(bullet("<b>Ghi chú:</b> PhotoPrism ghi log “support for PostgreSQL is experimental”; đã kiểm chứng ổn định với login, CRUD album, restart, backup/restore và load test đọc."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("4.2. Chiến lược backup"))
    story.append(make_table([
        ["Hạng mục", "Cấu hình"],
        ["Công cụ", "pg_dump --format=custom --no-owner --no-privileges (scripts/pg_backup.sh)"],
        ["Đích lưu", "/opt/myphotox/backups/myphotox-YYYYMMDD-HHMMSS.dump (trên ổ 30 GB của VM)"],
        ["Lịch chạy", "Cron 02:30 UTC hằng ngày: /etc/cron.d/myphotox-backup → pg_backup.sh >> backup.log 2>&1"],
        ["Retention", "Giữ dump 14 ngày (find -mtime +14 -delete); bản dump mới nhất được copy thêm về máy vận hành"],
        ["Kiểm chứng khôi phục", "restore_test.sh: tạo DB tạm myphotox_restore_test → pg_restore --exit-on-error → so sánh row count 4 bảng → DROP DATABASE tạm"],
    ], [4.4, 13.0]))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("4.3. Kết quả kiểm chứng restore"))
    story.append(make_table([
        ["Bảng", "Production", "Restore test", "Kết quả"],
        ["photos", "1185", "1185", "Khớp"],
        ["albums", "7", "7", "Khớp"],
        ["files", "1192", "1192", "Khớp"],
        ["auth_users", "4", "4", "Khớp"],
    ], [4.2, 4.2, 4.2, 4.8], align_center=[1, 2, 3]))
    story.append(Spacer(1, 2))
    story.append(P(
        "Dump mẫu <b>myphotox-20261223-163047.dump</b> có kích thước <b>395 KB</b>; quá trình restore vào DB tạm hoàn tất trong vài giây, sau đó DB tạm được drop. "
        "Kịch bản khôi phục thủ công khi có sự cố: dùng pg_restore --clean --if-exists vào DB myphotox rồi restart container myphotox. "
        "Minh chứng gốc: <b>docs/evidence/backup-restore.txt</b>."
    ))
    story.append(callout(
        "Điểm mạnh & rủi ro cần biết",
        "Backup/restore đã được kiểm chứng thực tế (không chỉ cấu hình). Rủi ro: dump nằm cùng ổ với DB nên cần copy định kỳ ra ngoài VM (đã copy bản mới nhất về máy vận hành); "
        "nếu dữ liệu tăng lớn, nên chuyển dump sang Azure Blob Storage hoặc managed backup.",
        bg=colors.HexColor("#eff6ff"), border=BLUE,
    ))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 5. HTTPS & bảo mật
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("5. HTTPS, bảo mật & quản lý bí mật"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("5.1. Chứng chỉ, domain & mã hóa"))
    story.append(make_table([
        ["Hạng mục", "Kết quả kiểm chứng"],
        ["Domain công khai", "20-24-207-66.sslip.io (sslip.io tự phân giải theo IP tĩnh 20.24.207.66); Grafana: grafana.20-24-207-66.sslip.io"],
        ["Chứng chỉ TLS", "Let's Encrypt — subject CN=20-24-207-66.sslip.io, issuer CN=YE1, hiệu lực 23/12/2026 15:03 UTC → 23/03/2027 15:03 UTC"],
        ["Chuyển hướng HTTP → HTTPS", "HTTP 308 Permanent Redirect với Location: https://20-24-207-66.sslip.io/ (Server: Caddy)"],
        ["Bảo vệ Grafana", "Caddy basic auth (bcrypt) + tài khoản Grafana; gọi thiếu auth trả 401 Unauthorized"],
        ["Cổng mạng", "NSG mở 80/443 Internet; 22 chỉ từ IP quản trị /32; PostgreSQL 5432 chỉ bind loopback trong VM"],
        ["Kiểm tra /health", "HTTPS trả 200 {\"status\":\"ok\",\"time\":\"...\"}"],
    ], [4.1, 13.3]))
    story.append(Spacer(1, 3))
    story.append(P(
        "Minh chứng gốc: <b>docs/evidence/https-cert.txt</b>. Chứng chỉ được Caddy tự động gia hạn trước khi hết hạn; khi đổi IP/domain chỉ cần cập nhật DNS record "
        "(hoặc để sslip.io tự sinh theo IP mới) và cấu hình lại Caddyfile."
    ))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("5.2. Quản lý bí mật"))
    story.append(bullet("Không commit file <b>.env</b>, <b>db.env</b>, <b>secrets.json</b>, khóa riêng SSH hay connection string đầy đủ lên GitHub. Repo chỉ chứa <b>.env.example</b> với giá trị mẫu."))
    story.append(bullet("Trên VM: <b>/opt/myphotox/.env</b> và <b>db.env</b> quyền <b>chmod 600</b>; mật khẩu admin, mật khẩu DB, basic auth hash và khóa ký token không xuất hiện trong báo cáo hay slide."))
    story.append(bullet("<b>.dockerignore</b> loại trừ .env*, .git, storage/, node_modules/, build outputs, file DB/tmp; <b>.gitignore</b> loại trừ .env* (trừ .env.example), *.local.*, key/token."))
    story.append(bullet("GitHub secret <b>AZURE_CREDENTIALS</b> chứa JSON service principal <b>gh-myphotox-deploy</b> (quyền Contributor giới hạn trong resource group rg-myphotox-prod), không phải quyền Owner/Subscription."))
    story.append(bullet("CI/CD deploy qua Azure control plane (<b>az vm run-command</b>) thay vì mở SSH 22 cho runner GitHub, giảm bề mặt tấn công."))
    story.append(bullet("Log và minh chứng được che token/header nhạy cảm trước khi lưu vào repo (T2-signup-flow.txt không ghi mật khẩu; t7-logs.txt đã lọc)."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("5.3. Bảo mật riêng cho API tự đăng ký (Phần B)"))
    story.append(make_table([
        ["Biện pháp", "Chi tiết triển khai"],
        ["Tắt/mặc định an toàn", "Chỉ bật khi PHOTOPRISM_SIGNUP=true (hoặc --signup); ở chế độ public hoặc khi tắt → 403 Registration disabled"],
        ["Chống mass assignment", "Form riêng form.Register chỉ có username, password, email, displayName; không bind role, SuperAdmin, CanLogin, id; user mới luôn provider=default, role=admin, SuperAdmin=false, CanLogin=true"],
        ["Giới hạn body & cache", "MaxAuthRequestBytes = 64 KB; Cache-Control: no-store; từ chối request đi qua CDN"],
        ["Rate limit", "Dùng chung bucket limiter.Login + limiter.Auth theo ClientIP; thành công mới hoàn token, thất bại không hoàn"],
        ["Validate", "Username bắt buộc ≤ 64 ký tự theo clean.Username; email tùy chọn nhưng phải hợp lệ; mật khẩu từ PHOTOPRISM_PASSWORD_LENGTH (mặc định 8) đến 72 ký tự"],
        ["Trùng & quota", "Username đã tồn tại (kể cả user đã xóa có thể restore) → 409; vượt UsersQuota → 403"],
        ["Audit", "Ghi audit log sự kiện create account kèm username (không ghi mật khẩu); lỗi trả i18n message keys"],
    ], [4.2, 13.2]))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 6. Monitoring & chi phí
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("6. Giám sát, log & chi phí vận hành"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("6.1. Monitoring stack tự quản"))
    story.append(P(
        "Bộ giám sát chạy dưới dạng container trên cùng VM, được cấu hình bằng docker-compose riêng trong /opt/myphotox/monitoring/ (và mô tả trong báo cáo này): "
        "Prometheus thu metric từ chính nó, node-exporter (CPU/RAM/disk/network của VM), cAdvisor (container) và ứng dụng; Grafana 11 hiển thị dashboard; "
        "Loki 3.0 lưu log do Promtail gửi lên (log container Docker và access log Caddy)."
    ))
    story.append(make_table([
        ["Thành phần", "Trạng thái kiểm chứng"],
        ["Danh sách container", "caddy, cadvisor (healthy), grafana, loki, myphotox (healthy), myphotox-postgres (healthy), node-exporter, prometheus, promtail"],
        ["Prometheus targets", "prometheus, node, cadvisor đều health=up; query up: node=1, prometheus=1, cadvisor=1"],
        ["Metric mẫu", "CPU node ~2,94–3,98%; RAM ~26,16% (4 GB, còn ~2,9 GB available); disk / dùng 6,6 GB / 29 GB (24%)"],
        ["Grafana", "Phiên bản 11.0.0, database=ok; datasource Prometheus + Loki; 3 dashboard: Node Exporter Full, Cadvisor exporter, Docker monitoring"],
        ["Loki", "Sẵn sàng HTTP 200; label container, filename, job, service_name, stream; truy vấn được log app myphotox và log Caddy 4xx (T3/T6)"],
        ["Azure Monitor", "Platform metrics VM (CPU, network, disk) được thu thập qua az monitor metrics list; lưu trong az-monitor-vm-metrics.json"],
        ["Cảnh báo log", "Grafana/Loki cho phép lọc log lỗi 4xx/5xx; app log ghi sự kiện khởi động, shutdown, config, index"],
    ], [3.6, 13.8]))
    story.append(Spacer(1, 2))
    story.extend(img_flow(ROOT / "assets" / "monitoring-idle.png", 16.4, "Hình 2. Mức sử dụng CPU, RAM, disk của VM (Prometheus; CPU lấy trong 6 phút quanh load test)."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("6.2. Ước tính chi phí & cảnh báo ngân sách"))
    story.append(make_table([
        ["Khoản mục", "Đơn giá / cách tính", "USD/tháng"],
        ["VM Standard_B2als_v2 (Linux)", "$0,0526/giờ × 730 giờ", "38,40"],
        ["OS disk 30 GB Standard SSD LRS (E4)", "E4 32 GiB — $2,40/tháng", "2,40"],
        ["Public IP Standard Static", "$0,005/giờ × 730 giờ", "3,65"],
        ["PostgreSQL 16 local container", "Dùng chung VM/disk — không phụ trội", "0,00"],
        ["Monitoring + DNS sslip.io + TLS Let's Encrypt", "Chạy cùng VM; Let's Encrypt miễn phí", "0,00"],
        ["Tổng ước tính", "Chưa gồm VAT & băng thông vượt 100 GB/tháng", "44,45"],
    ], [6.6, 7.0, 3.8], align_center=[2]))
    story.append(Spacer(1, 3))
    story.extend(img_flow(ROOT / "assets" / "cost-breakdown.png", 16.0, "Hình 3. Phân rã chi phí ước tính theo giá retail East Asia (Azure Retail Prices API, 23/12/2026)."))
    story.append(callout(
        "Cảnh báo ngân sách",
        "Azure Budget <b>myphotox-monthly-budget</b> đặt ngân sách <b>30 USD/tháng</b> cho resource group rg-myphotox-prod với 3 alert thực tế (Actual) ở ngưỡng "
        "<b>50% / 80% / 100%</b>, gửi email về quantran2k6@gmail.com. Vì chi phí ước tính 44,45 USD/tháng, ngưỡng 50% (15 USD) và 80% (24 USD) sẽ cảnh báo sớm; nên nâng ngân sách lên khoảng 50 USD nếu muốn theo dõi sát chi phí thực tế. "
        "Sau khi chấm bài, chạy scripts/destroy.ps1 để xóa resource group và dừng phát sinh phí.",
        bg=AMBER_BG, border=AMBER,
    ))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 7. CI/CD & test tự động
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("7. CI/CD & kiểm thử tự động (Phần B)"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(P(
        "Workflow <b>.github/workflows/ci-cd.yml</b> chạy khi push lên main, tạo tag v*, mở pull request vào main hoặc workflow_dispatch. "
        "Quy trình gồm 4 job tuần tự: <b>Frontend CI</b> và <b>Backend CI</b> chạy song song; khi cả hai pass, <b>Docker CD (GHCR)</b> build/push image; "
        "sau đó <b>Deploy to Azure VM</b> cập nhật ứng dụng đang chạy và kiểm tra health qua HTTPS công khai."
    ))
    story.extend(img_flow(ROOT / "assets" / "ci-pipeline.png", 17.2, "Hình 4. Pipeline CI/CD hoàn tất 4/4 job trong run 51405559816 (tag v1.0, commit 846c014)."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("7.1. Kết quả run 51405559816 (tag v1.0)"))
    story.append(make_table([
        ["Job", "Thời gian", "Nội dung & kết quả"],
        ["Frontend CI", "34 s", "npm install --ignore-scripts; npm --workspace=frontend run security:scan-xss → PASS; Vite build + precompress → PASS"],
        ["Backend CI", "68 s", "go mod verify; go vet; go build (không link TensorFlow); go test config/form/API signup → PASS"],
        ["Docker CD (GHCR)", "32 s", "docker/build-push-action@v6; tags v1.0, latest, sha-846c014; digest sha256:4a81e5e8…a541b38 (GHCR public pull OK)"],
        ["Deploy to Azure VM", "45 s", "azure/login@v2; az vm run-command invoke (POSIX sh) pull :v1.0, retag :latest, compose up --force-recreate; DEPLOY_OK; verify /health + version 846c014 → PASS"],
    ], [3.4, 1.7, 12.3]))
    story.append(Spacer(1, 3))
    story.append(P(
        "<b>Sự cố CI & deploy đã xử lý:</b> run 51388639346 (commit f1477b3) pass Frontend CI nhưng Backend CI fail vì checkout CI chưa có thư mục storage/ → thêm bước <b>mkdir -p storage</b> (commit 5803dd9), run 51389859849 xanh 4/4 job. "
        "Secret AZURE_CREDENTIALS ban đầu tạo theo cờ --sdk-auth (Azure CLI mới đã bỏ) → tạo lại JSON {clientId, clientSecret, subscriptionId, tenantId} cho service principal gh-myphotox-deploy. "
        "Khi kiểm tra VM phát hiện script deploy cũ dùng <b>set -euo pipefail</b> không hợp lệ với /bin/sh (dash) của az vm run-command nên job xanh nhưng container chưa đổi; commit 846c014 viết lại script theo POSIX sh (set -eu), in DEPLOY_OK và chỉ pass khi container dùng đúng image ID mới + /api/v1/config trả đúng version. "
        "Run main 51403847456 (commit 846c014) xác nhận deploy thật (digest 1f74da4e…); tag v1.0 trỏ commit 846c014 → run 51405559816 DEPLOY_OK với digest 4a81e5e8…"
    ))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("7.2. Unit test backend & frontend"))
    story.append(make_table([
        ["Lệnh / kiểm thử", "Phạm vi kiểm chứng"],
        ["go test ./internal/config (SignUp tests)", "Option/flag/env SignUp; getter SignUp() trả false ở chế độ public; ClientConfig JSON có trường signup"],
        ["go test ./internal/form -run '^TestRegister'", "form.Register chỉ bind 4 trường an toàn; bỏ qua role, SuperAdmin, CanLogin, id"],
        ["go test ./internal/api -run '^TestRegisterUser$'", "10 subtest: tắt signup 403, JSON lỗi 400, body quá lớn 413, username rỗng/quá dài 400, email sai 400, mật khẩu ngắn 400, trùng username 409, thành công 201 + đăng nhập được, field đặc quyền bị bỏ qua"],
        ["Frontend", "security:scan-xss PASS; Vite build PASS (local Windows sau khi sửa overlayResolver chuẩn hóa dấu / và CI Linux); bundle chứa register.vue"],
    ], [6.8, 10.6]))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("7.3. Phát hành phiên bản & deploy"))
    story.append(bullet("Tag annotated <b>v1.0</b> (object 68387fac…) trỏ commit <b>846c014</b>; pipeline tag run <b>51405559816</b> success 4/4: build/push <b>ghcr.io/quanq026/myphotox:v1.0</b> (cùng latest và sha-846c014, digest sha256:4a81e5e8…), deploy job pull đúng :v1.0, retag latest, recreate container và xác nhận <b>DEPLOY_OK</b>."))
    story.append(bullet("Trên nhánh main, image được gắn tag <b>latest</b> và <b>sha-&lt;commit&gt;</b>; docker-compose.prod.yml mặc định ghim <b>v1.0</b> để clone repo chạy ổn định. Sau commit tài liệu, VM được ghim lại image v1.0 — kiểm tra: /health 200, /api/v1/config version 846c014…, signup=true."))
    story.append(bullet("Deploy không phụ thuộc SSH: GitHub runner đăng nhập Azure bằng service principal, gọi <b>az vm run-command invoke</b> (RunShellScript chạy bằng /bin/sh nên script viết theo POSIX sh: set -eu, chờ đúng image ID, in DEPLOY_OK); bước cuối kiểm tra HTTPS <b>/health</b> và <b>version</b> trong /api/v1/config bằng GITHUB_SHA."))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 8. Self-registration
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("8. Phần B — Luồng tự đăng ký tài khoản & tài khoản demo"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(P(
        "Ở Phần A, ứng dụng chưa có chức năng tự đăng ký; tài khoản demo được tạo thủ công bằng CLI <b>myphotox users add</b>. "
        "Phần B bổ sung luồng tự đăng ký hoàn chỉnh từ giao diện đến API, có kiểm soát bảo mật và unit test, đồng thời giữ khả năng tắt hoàn toàn bằng cấu hình. "
        "Khi bật <b>PHOTOPRISM_SIGNUP=true</b> (hoặc cờ <b>--signup</b>, option <b>SignUp</b>), server trả <b>signup: true</b> trong <b>GET /api/v1/config</b>; "
        "giao diện hiển thị nút <b>Create Account</b> ở trang đăng nhập và mở trang <b>/library/register</b>."
    ))
    story.extend(img_flow(ROOT / "assets" / "signup-flow.png", 17.2, "Hình 5. Luồng tự đăng ký tài khoản từ giao diện đến API, xử lý an toàn và tự đăng nhập."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("8.1. Thay đổi backend"))
    story.append(bullet("<b>internal/config:</b> thêm option SignUp, flag --signup, đọc biến môi trường PHOTOPRISM_SIGNUP; getter SignUp() trả false khi AuthMode=public; thêm trường ClientConfig.SignUp (JSON signup) và dòng report signup."))
    story.append(bullet("<b>internal/form/register.go:</b> định nghĩa form.Register chỉ gồm UserName, Password, UserEmail, DisplayName — cố tình không có các trường đặc quyền để chống mass assignment."))
    story.append(bullet("<b>internal/api/register.go:</b> đăng ký route POST /api/v1/register trong internal/server/routes.go. Handler kiểm tra signup (403 nếu tắt), chặn CDN/không cache, giới hạn body 64 KB, bind JSON, rate limit, validate username/email/password, kiểm tra trùng username (409) và quota (403), tạo user qua entity.AddUser với provider default, role admin, SuperAdmin=false, CanLogin=true, trả 201 MsgAccountCreated."))
    story.append(bullet("<b>Kiểm thử:</b> internal/config/config_auth_test.go, client_config_test.go; internal/form/register_test.go; internal/api/register_test.go (10 subtest) — tất cả chạy trong CI."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("8.2. Thay đổi frontend"))
    story.append(bullet("<b>frontend/src/page/auth/register.vue:</b> form đăng ký (username, email, mật khẩu + xác nhận), validate phía client, gọi POST /api/v1/register với {username, password, email}; thành công thì tự động đăng nhập qua session (username/password) và chuyển vào thư viện."))
    story.append(bullet("<b>frontend/src/page/auth/login.vue:</b> hiển thị nút Create Account khi registerUri hoặc signup được bật; nếu signup nội bộ thì điều hướng tới route register, ngược lại mở registerUri bên ngoài."))
    story.append(bullet("<b>frontend/src/app/routes.js:</b> thêm route /register ánh xạ tới register.vue (truy cập thực tế qua /library/register)."))
    story.append(bullet("<b>frontend/vite.plugins.mjs:</b> sửa overlayResolver để chuẩn hóa dấu / trên Windows, giúp npm run build chạy được ở local; CI Linux cũng pass."))
    story.append(bullet("<b>docker-compose.prod.yml & .env.example:</b> bổ sung biến PHOTOPRISM_SIGNUP, POSTGRES_*, MYPHOTOX_IMAGE_TAG; .env.example chỉ chứa giá trị mẫu, không có mật khẩu thật."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("8.3. Kiểm chứng trên production"))
    story.append(make_table([
        ["Kiểm tra", "Kết quả thực tế"],
        ["GET /api/v1/config", "signup=true, authMode=password"],
        ["GET /library/register", "HTTP 200, 16.678 bytes, tải app bundle static/build/app.*"],
        ["POST /api/v1/register (hợp lệ)", "HTTP 201 {\"code\":201,\"message\":\"Account created\",\"messageId\":\"Account created\"}"],
        ["Đăng ký trùng username", "HTTP 409 (unit test xác nhận ErrAlreadyExists)"],
        ["Mật khẩu ngắn / email sai", "HTTP 400 (ErrInvalidPassword / ErrInvalidName)"],
        ["POST /api/v1/session với user mới", "HTTP 200, token dài 48 ký tự; user role=admin, superAdmin=false, canLogin=true"],
        ["GET /api/v1/photos?count=3", "HTTP 200, trả 3 ảnh"],
        ["PostgreSQL auth_users", "signup1798046695|admin|f|t; tổng auth_users=7 (4 gốc + 3 user kiểm thử)"],
        ["Field đặc quyền trong payload", "role, SuperAdmin, UserRole, CanLogin, id bị bỏ qua; user vẫn admin, SuperAdmin=false"],
    ], [5.2, 12.2]))
    story.append(Spacer(1, 2))
    story.append(Preformatted(
        "# Example API call (use a throwaway username/password; never commit real credentials)\n"
        "curl -i -X POST https://20-24-207-66.sslip.io/api/v1/register \\\n"
        "  -H 'Content-Type: application/json' \\\n"
        "  -d '{\"username\":\"demo2\",\"password\":\"<mat-khau-manh>\",\"email\":\"demo2@example.com\"}'\n"
        "curl -s https://20-24-207-66.sslip.io/api/v1/config | jq '.signup'   # -> true",
        styles["Code"],
    ))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 9. Test results / load test
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("9. Kết quả kiểm thử T1–T7, load test & phân tích"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("9.1. Tổng hợp T1–T7"))
    story.append(make_table([
        ["Mã", "Tình huống", "Kết quả", "Minh chứng"],
        ["T1", "Mở URL công khai", "PASS — HTTP 200 → /library/login, title MyPhotoX, 16.666 bytes; TLS Let's Encrypt", "T1-T7-phaseA.txt, https-cert.txt"],
        ["T2", "Đăng ký & đăng nhập", "PASS — Phase A: demo login + 3 ảnh; Phase B: đăng ký mới 201 → login 200, role admin/superAdmin=false, 3 ảnh, DB khớp", "T1-T7-phaseA.txt, T2-signup-flow.txt"],
        ["T3", "Thêm / sửa / xóa album", "PASS — tạo UID atqib3567cpoop6c, update đổi title/desc, delete set deleted_at; GET sau xóa 404", "T1-T7-phaseA.txt"],
        ["T4", "Khởi động lại ứng dụng", "PASS — vẫn photos=1185, files=1192, albums=7, auth_users=4, demo=1; album T3 còn trong DB", "T1-T7-phaseA.txt"],
        ["T5", "Gọi /health", "PASS — HTTP 200 {\"status\":\"ok\",\"time\":\"2026-12-23T16:28:16Z\"}", "T1-T7-phaseA.txt"],
        ["T6", "Dữ liệu không hợp lệ", "PASS — JSON lỗi 400, sai mật khẩu 401, sau đó /health vẫn 200", "T1-T7-phaseA.txt"],
        ["T7", "Xem log & metric", "PASS — app log + Caddy/Loki ghi request 400/401/404; Prometheus 3/3 target up; Grafana ok", "t7-logs.txt, monitoring-check.txt"],
    ], [1.0, 3.0, 8.6, 4.8]))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("9.2. Load test k6 & phân tích"))
    story.append(P(
        "Kịch bản <b>scripts/k6.js</b> chạy 3 stage: 10 giây tăng lên 10 VUs, 20 giây giữ 30 VUs, 10 giây giảm về 0 (tổng 40 giây). "
        "Mỗi vòng gọi <b>/health</b>; mỗi 5 vòng gọi <b>/</b> (không follow redirect, chấp nhận 200/302/307); mỗi 10 vòng gọi <b>/api/v1/status</b>; nghỉ 1 giây giữa các vòng. "
        "Threshold đặt <b>http_req_failed &lt; 1%</b> và <b>p(95) &lt; 500 ms</b>."
    ))
    story.append(make_table([
        ["Chỉ số", "Kết quả", "Đánh giá"],
        ["Tổng request / thông lượng", "810 request — 19,9 req/s", "Ổn định trong suốt 40 giây"],
        ["Check đạt", "810/810 (100%), 0 failed", "Vượt ngưỡng yêu cầu"],
        ["Lỗi HTTP", "0,00% (0/810)", "Không có lỗi 4xx/5xx"],
        ["Latency", "avg 1,81 ms • median 1,16 ms • p90 2,67 ms • p95 5,43 ms • max 16,57 ms", "p95 thấp hơn ngưỡng 500 ms ~92 lần"],
        ["Iterations / VUs", "603 vòng (14,81 vòng/s); 30 VUs; 0 VU bị interrupt", "Không nghẽn hàng đợi"],
        ["Tài nguyên quanh test", "CPU node: min 2,19% / avg 3,98% / max 7,61% (25 mẫu/6 phút)", "Còn nhiều dư địa CPU"],
    ], [3.8, 7.6, 6.0]))
    story.append(Spacer(1, 2))
    story.extend(img_flow(ROOT / "assets" / "loadtest-summary.png", 16.4, "Hình 6. Tóm tắt kết quả k6: latency phân vị và độ tin cậy 810/810 check."))
    story.append(P(
        "<b>Phân tích:</b> với 30 VUs đồng thời, độ trễ p95 chỉ 5,43 ms và CPU VM tối đa 7,61% — cấu hình Standard_B2als_v2 (2 vCPU, 4 GB RAM) đáp ứng tốt tải đọc công khai và còn nhiều headroom. "
        "Tuy nhiên, kịch bản hiện tại chỉ kiểm tra các endpoint đọc công khai (/health, /, /api/v1/status), chưa bao gồm đăng nhập, upload ảnh, CRUD album hay tìm kiếm dữ liệu lớn. "
        "Hạn chế này được ghi nhận để bổ sung kịch bản load test có xác thực và theo dõi latency PostgreSQL/tiến trình Go ở giai đoạn tiếp theo."
    ))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("9.3. Backup/restore & IaC"))
    story.append(make_table([
        ["Hạng mục", "Kết quả"],
        ["Backup/restore", "PASS — dump 395 KB; restore DB tạm khớp photos=1185, albums=7, files=1192, auth_users=4; đã drop DB tạm"],
        ["IaC", "az bicep build exit 0; az deployment group validate → provisioningState: Succeeded với tham số mẫu"],
        ["CI/CD", "Run 51405559816 (tag v1.0): 4/4 job success; Frontend 34 s, Backend 68 s, Docker 32 s, Deploy 45 s (DEPLOY_OK + verify version)"],
    ], [3.4, 14.0]))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 10. Đánh giá, hạn chế, hướng phát triển
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("10. Đánh giá, hạn chế & hướng phát triển"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("10.1. Điểm đã làm được"))
    story.append(bullet("<b>Đủ yêu cầu bắt buộc:</b> ứng dụng web công khai HTTPS, Docker, PostgreSQL 16 (không SQLite production), secret qua env, log + metric, cảnh báo ngân sách và ước tính chi phí, T1–T7 PASS, backup/restore kiểm chứng, redeploy tự động, có script dọn tài nguyên."))
    story.append(bullet("<b>Đủ 5 điểm cộng:</b> CI/CD hoàn chỉnh 4 job (có go test + deploy Azure), HTTPS + domain Let's Encrypt, backup/restore kiểm chứng bằng số liệu, IaC Bicep được build/validate, load test k6 kèm phân tích latency & CPU."))
    story.append(bullet("<b>Phần B hoàn thiện:</b> self-registration backend + frontend + unit tests + kiểm chứng production; .env.example, docker-compose.prod.yml, README, báo cáo, slide, kịch bản video, bảng phân công; tag v1.0."))
    story.append(bullet("<b>Tối ưu chi phí:</b> chuyển managed PostgreSQL sang container local tiết kiệm ~25,68 USD/tháng; tổng ước tính ~44,45 USD/tháng; có budget alert và hướng dẫn xóa tài nguyên."))
    story.append(bullet("<b>Bảo mật:</b> không lưu secret trong repo; NSG tối thiểu; PostgreSQL không lộ Internet; Grafana basic auth; API đăng ký chống mass assignment, rate limit, validate, audit không ghi mật khẩu."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("10.2. Hạn chế"))
    story.append(bullet("PostgreSQL còn ở mức “experimental” theo PhotoPrism; chưa kiểm thử tải ghi đồng thời quy mô lớn (upload/index nhiều ảnh cùng lúc)."))
    story.append(bullet("Tài khoản tự đăng ký nhận role admin (theo thiết kế quyền truy cập thư viện của bản Lite) nhưng không phải super admin; môi trường công khai lâu dài nên tắt PHOTOPRISM_SIGNUP sau khi chấm hoặc bổ sung phê duyệt/email verification."))
    story.append(bullet("Backup đặt cùng ổ đĩa với DB; chưa có tự động đẩy lên object storage ngoài VM; chưa có cảnh báo khi backup thất bại."))
    story.append(bullet("Load test mới phủ endpoint đọc công khai; chưa có test upload/CRUD/tìm kiếm; chưa có APM/tracing chuyên sâu."))
    story.append(bullet("Domain sslip.io không nằm trong Public Suffix List, có thể gặp rate limit Let's Encrypt khi deploy lại nhiều lần; nên dùng domain riêng nếu triển khai lâu dài."))
    story.append(bullet("Các bạn cùng nhóm (nếu bài nộp theo nhóm nhiều người) chưa được ghi nhận trong lịch sử commit; cần bổ sung vào docs/contributions.md trước khi nộp chính thức."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("10.3. Hướng phát triển"))
    story.append(bullet("Chuyển backup dump sang Azure Blob Storage (hoặc dùng Azure Backup) và thêm cảnh báo khi cron thất bại; kiểm thử restore định kỳ tự động."))
    story.append(bullet("Mở rộng load test k6 có đăng nhập, upload ảnh, CRUD album, tìm kiếm; đo latency DB, bộ nhớ tiến trình Go/vips; cân nhắc nâng VM hoặc tách DB khi dữ liệu tăng."))
    story.append(bullet("Thêm xác thực email/duyệt tài khoản cho self-registration, giới hạn role mặc định chặt hơn hoặc chỉ cho phép đăng ký qua invite; thêm CAPTCHA/bot protection."))
    story.append(bullet("Dùng domain riêng + Azure DNS, bật HTTPS đầy đủ; thêm alert Prometheus/Grafana (Alertmanager) gửi email/Telegram khi CPU/RAM/disk hoặc ứng dụng down."))
    story.append(bullet("Bổ sung Terraform/Bicep mở rộng cho monitoring, tự động upload config ban đầu (không chứa secret) và quy trình blue-green/canary khi deploy."))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("10.4. Kết luận"))
    story.append(P(
        "Đồ án đã xây dựng và vận hành thành công MyPhotoX trên Microsoft Azure với đầy đủ yêu cầu kỹ thuật của đề bài và cả 5 điểm cộng. "
        "Hệ thống không chỉ dừng ở mức “chạy được”: luồng tự đăng ký được kiểm chứng trên production, quy trình CI/CD tự động test/build/deploy qua GitHub Actions, "
        "dữ liệu PostgreSQL được backup/restore kiểm chứng, hạ tầng được mô tả bằng Bicep, chi phí được ước tính từ API giá Azure và giám sát bằng Prometheus/Grafana/Loki kết hợp Azure Monitor/Budget. "
        "Các hạn chế còn lại (backup ngoài VM, load test ghi dữ liệu, chính sách đăng ký công khai) đã được nhận diện rõ ràng kèm hướng khắc phục."
    ))
    story.append(Spacer(1, 6))
    story.append(callout(
        "Thông tin nộp bài",
        "Repo: https://github.com/quanq026/myphotox  •  Ứng dụng: https://20-24-207-66.sslip.io/  •  Tag phát hành: v1.0  •  "
        "Tài liệu kèm theo: README.md, docs/test-results.md, docs/contributions.md, docs/slides.pptx, docs/video-script.md, docs/evidence/*. "
        "Sau khi chấm điểm, chạy scripts/destroy.ps1 (hoặc az group delete) để xóa tài nguyên Azure.",
        bg=colors.HexColor("#eff6ff"), border=BLUE,
    ))
    story.append(Spacer(1, 12))

    # =====================================================================
    # 11. References & appendices
    # =====================================================================
    story.append(CondPageBreak(5.2 * cm))
    story.append(H1("11. Tài liệu tham khảo & phụ lục"))
    story.append(rule(BLUE, 1.2, 0, 7))
    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("11.1. Tài liệu tham khảo"))
    refs = [
        "Microsoft Azure — Bicep documentation: https://learn.microsoft.com/azure/azure-resource-manager/bicep/",
        "Microsoft Azure — Virtual Machines pricing & Retail Prices API: https://azure.microsoft.com/pricing/details/virtual-machines/linux/",
        "Microsoft Azure — Azure Budgets & Cost Management: https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets",
        "PhotoPrism — Documentation: https://docs.photoprism.app/ (bản rút gọn Lite fork của repo quanq026/myphotox)",
        "Caddy Web Server — Automatic HTTPS & reverse_proxy: https://caddyserver.com/docs/",
        "Let's Encrypt — ACME & rate limits: https://letsencrypt.org/docs/rate-limits/",
        "Prometheus, Grafana, Loki, Promtail documentation: https://prometheus.io/docs/, https://grafana.com/docs/",
        "k6 — Load testing documentation & thresholds: https://k6.io/docs/",
        "GitHub Actions — Workflow syntax, docker/metadata-action, azure/login: https://docs.github.com/actions",
        "PostgreSQL 16 — pg_dump / pg_restore: https://www.postgresql.org/docs/16/backup-dump.html",
        "Vue 3 / Vuetify 4 / Vite documentation: https://vuejs.org/, https://vuetifyjs.com/, https://vite.dev/",
    ]
    for r in refs:
        story.append(bullet(p_esc(r), small=True))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("11.2. Phụ lục A — Danh mục minh chứng"))
    story.append(make_table([
        ["Tệp minh chứng", "Nội dung"],
        ["docs/evidence/T1-T7-phaseA.txt", "Kết quả T1–T7 (Phase A)"],
        ["docs/evidence/T2-signup-flow.txt", "Kiểm chứng self-registration Phase B trên production"],
        ["docs/evidence/backup-restore.txt", "Backup + restore test PostgreSQL local"],
        ["docs/evidence/https-cert.txt", "Chứng chỉ Let's Encrypt, HTTP 308 → HTTPS, Grafana 401"],
        ["docs/evidence/monitoring-check.txt", "Container, Prometheus targets, Grafana, Loki"],
        ["docs/evidence/t7-logs.txt", "Log app, Caddy access log, Loki query (đã che token)"],
        ["docs/evidence/k6-loadtest.txt", "Kết quả k6 load test đầy đủ"],
        ["docs/evidence/load-metrics.txt", "CPU node từ Prometheus quanh load test"],
        ["docs/evidence/ci-run-51389859849.txt", "Run 51389859849 (main, 5803dd9): 4/4 job xanh (trước khi sửa deploy script)"],
        ["docs/evidence/ci-run-51403847456.txt", "Run 51403847456 (main, 846c014): sửa deploy POSIX sh, DEPLOY_OK + verify version; digest sha256:1f74da4e…"],
        ["docs/evidence/release-v1.0.txt", "Phát hành v1.0: run 51405559816, GHCR digest sha256:4a81e5e8…, deploy DEPLOY_OK, kiểm tra public/VM"],
    ], [6.4, 11.0]))

    story.append(CondPageBreak(10.0 * cm))
    story.append(H2("11.3. Phụ lục B — Lệnh vận hành nhanh"))
    story.append(Preformatted(
        "# Check public application\n"
        "curl -fsS https://20-24-207-66.sslip.io/health\n"
        "curl -fsS https://20-24-207-66.sslip.io/api/v1/config | jq '.signup, .authMode'\n\n"
        "# SSH to VM (private key is not stored in the repository)\n"
        "ssh -i C:\\Users\\Wuan\\.ssh\\id_ed25519_myphotox_azure azureuser@20.24.207.66\n"
        "docker ps --format '{{.Names}} | {{.Status}}'\n"
        "docker logs -f --tail 100 myphotox\n"
        "docker logs -f --tail 100 myphotox-postgres\n\n"
        "# Backup + verified restore (reads db.env chmod 600 on the VM)\n"
        "bash /opt/myphotox/backups/pg_backup.sh\n"
        "bash /opt/myphotox/backups/restore_test.sh\n\n"
        "# Delete all Azure resources after grading\n"
        "powershell -File scripts\\destroy.ps1\n"
        "# or: az group delete --name rg-myphotox-prod --yes --no-wait",
        styles["Code"],
    ))

    story.append(CondPageBreak(3.0 * cm))
    story.append(H2("11.4. Phụ lục C — Phân công & đóng góp"))
    story.append(make_table([
        ["Thành viên", "Vai trò", "Nội dung chính", "Tỷ lệ"],
        ["Trần Quân (quanq026)", "Trưởng nhóm, Full-stack / DevOps", "Phần A: hạ tầng Azure/Bicep, PostgreSQL, HTTPS, monitoring, backup/restore, T1–T7, k6, IaC. Phần B: self-registration backend + frontend, .env.example, docker-compose.prod.yml, CI/CD go test + deploy, tag v1.0, README, báo cáo/slide/video", "100%"],
        ["Tổng cộng", "", "", "100%"],
    ], [3.2, 3.1, 8.8, 2.3], align_center=[3]))
    story.append(Spacer(1, 2))
    story.append(P(
        "<i>Ghi chú minh bạch: lịch sử commit và minh chứng vận hành hiện ghi nhận 01 thành viên thực hiện là Trần Quân (100%). "
        "Nếu bài nộp theo nhóm nhiều thành viên, nhóm cần bổ sung họ tên, MSSV và tỷ lệ đóng góp thực tế của các thành viên còn lại vào docs/contributions.md.</i>",
        "BodySmall",
    ))

    story.append(Spacer(1, 4))
    story.append(Paragraph("11.5. Phụ lục D — Checklist trước khi nộp", styles["H2"]))
    story.append(make_table([
        ["Hạng mục", "Trạng thái", "Ghi chú"],
        ["Repo public đầy đủ source, docs, infra, scripts; không chứa secret", "ĐẠT", "github.com/quanq026/myphotox; .env.example chỉ có giá trị mẫu"],
        ["README theo checklist đề bài", "ĐẠT", "Thành viên, kiến trúc, công nghệ, chạy local, build Docker, deploy Azure, biến môi trường, test/log, backup/restore, xóa tài nguyên"],
        ["Báo cáo PDF 10–20 trang", "ĐẠT", "docs/report.pdf (17 trang, có TOC, hình vẽ, bảng số liệu)"],
        ["Slide thuyết trình", "ĐẠT", "docs/slides.pptx (17 slide, kèm speaker notes)"],
        ["Kịch bản video demo 5–7 phút", "ĐẠT", "docs/video-script.md (quay màn hình theo kịch bản trước khi nộp video)"],
        ["Tag phát hành v1.0 + image GHCR v1.0", "ĐẠT", "tag annotated v1.0 → commit 846c014; run 51405559816 build/push :v1.0 (digest 4a81e5e8…) + DEPLOY_OK"],
        ["Ứng dụng công khai HTTPS + health", "ĐẠT", "https://20-24-207-66.sslip.io/health → 200 ok"],
        ["Bảng phân công & tỷ lệ đóng góp", "ĐẠT", "docs/contributions.md (01 thành viên 100%; bổ sung nếu nhóm nhiều người)"],
        ["Dọn tài nguyên Azure sau khi chấm", "SẴN SÀNG", "scripts/destroy.ps1 hoặc az group delete -n rg-myphotox-prod --yes"],
    ], [6.2, 2.0, 9.2]))

    # Build twice so TOC page numbers resolve
    doc.multiBuild(story)
    print(f"saved {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    build_report()
    try:
        import fitz
        d = fitz.open(str(OUT))
        print(f"pages={d.page_count}")
    except Exception as exc:  # pragma: no cover
        print("page-count check skipped:", exc)
