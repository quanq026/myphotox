"""Shared layout helpers for the MyPhotoX slide deck (python-pptx)."""
from pathlib import Path

from PIL import Image
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

SLIDE_W = 13.333
SLIDE_H = 7.5

NAVY_DARK = RGBColor(0x0B, 0x12, 0x20)
NAVY = RGBColor(0x0F, 0x27, 0x42)
NAVY_SOFT = RGBColor(0x13, 0x2A, 0x45)
CYAN = RGBColor(0x22, 0xD3, 0xEE)
SKY = RGBColor(0x38, 0xBD, 0xF8)
BLUE = RGBColor(0x25, 0x63, 0xEB)
TEAL = RGBColor(0x0E, 0x74, 0x90)
GREEN = RGBColor(0x05, 0x96, 0x69)
GREEN_BG = RGBColor(0xEC, 0xFD, 0xF5)
AMBER = RGBColor(0xB4, 0x53, 0x09)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
RED = RGBColor(0xB9, 0x1C, 0x1C)
RED_BG = RGBColor(0xFE, 0xF2, 0xF2)
INK = RGBColor(0x1F, 0x29, 0x37)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
ICE = RGBColor(0xE0, 0xF2, 0xFE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xCB, 0xD5, 0xE1)

FONT_HEAD = "Segoe UI"
FONT_BODY = "Segoe UI"
FONT_MONO = "Consolas"

DECK_TOTAL = 17


def _rgb_hex(c):
    return "%02X%02X%02X" % (c[0], c[1], c[2])


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _style_run(run, size, color, bold, italic, font):
    f = run.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color


def _set_east_asian(run, font):
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        rPr.append(ea)
    ea.set("typeface", font)


def text(slide, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         margin=0.03, wrap=True):
    """paras: list of dicts or str.
    dict keys: text | runs=[(text, opts)], size, color, bold, italic, font,
    space_before, space_after, line_spacing, align
    """
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    for i, spec in enumerate(paras):
        if isinstance(spec, str):
            spec = {"text": spec}
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = spec.get("align", align)
        if "line_spacing" in spec:
            para.line_spacing = spec["line_spacing"]
        para.space_before = Pt(spec.get("space_before", 0))
        para.space_after = Pt(spec.get("space_after", 0))
        size = spec.get("size", 12)
        color = spec.get("color", INK)
        bold = spec.get("bold", False)
        italic = spec.get("italic", False)
        font = spec.get("font", FONT_BODY)
        runs = spec.get("runs")
        if runs is None:
            runs = [(spec.get("text", ""), {})]
        for r_text, r_opts in runs:
            run = para.add_run()
            run.text = r_text
            _style_run(
                run,
                r_opts.get("size", size),
                r_opts.get("color", color),
                r_opts.get("bold", bold),
                r_opts.get("italic", italic),
                r_opts.get("font", font),
            )
            _set_east_asian(run, r_opts.get("font", font))
    return box


def rect(slide, x, y, w, h, fill, line=None, radius=None, line_w=0.75, shadow=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shp.adjustments[0] = radius
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    if not shadow:
        shp.shadow.inherit = False
    shp.text_frame.text = ""
    return shp


def card(slide, x, y, w, h, title=None, body=None, accent=BLUE, fill=WHITE,
         border=BORDER, title_color=NAVY, body_color=SLATE, title_size=12.5,
         body_size=10.5, radius=0.06, pad=0.16, title_bold=True):
    rect(slide, x, y, w, h, fill, border, radius=radius, line_w=0.75)
    if accent is not None:
        rect(slide, x, y + 0.10, 0.055, max(0.15, h - 0.20), accent, radius=0.5)
    ty = y + pad * 0.72
    if title:
        text(slide, x + pad, ty, w - pad * 1.6, 0.32,
             [{"text": title, "size": title_size, "bold": title_bold, "color": title_color,
               "font": FONT_HEAD}], anchor=MSO_ANCHOR.TOP)
        ty += 0.30 + max(0, title_size - 11) * 0.022
    if body:
        items = body if isinstance(body, list) else [body]
        paras = []
        for b in items:
            if isinstance(b, str):
                paras.append({"text": b, "size": body_size, "color": body_color,
                              "space_after": 2.5, "line_spacing": 1.04})
            else:
                d = {"size": body_size, "color": body_color, "space_after": 2.5,
                     "line_spacing": 1.04}
                d.update(b)
                paras.append(d)
        text(slide, x + pad, ty, w - pad * 1.65, y + h - ty - pad * 0.4, paras)
    return


def chip(slide, x, y, w, h, label, fill=GREEN_BG, color=GREEN, size=9.5, bold=True,
         border=None, radius=0.25, align=PP_ALIGN.CENTER):
    rect(slide, x, y, w, h, fill, border, radius=radius)
    text(slide, x + 0.04, y, w - 0.08, h,
         [{"text": label, "size": size, "bold": bold, "color": color, "align": align,
           "font": FONT_HEAD}], anchor=MSO_ANCHOR.MIDDLE, margin=0.01)


def pic_fit(slide, path, x, y, w, h, border=None, align="center"):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    if align == "center":
        px = x + (w - dw) / 2
    elif align == "right":
        px = x + w - dw
    else:
        px = x
    py = y + (h - dh) / 2
    pic = slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(dw), Inches(dh))
    if border is not None:
        pic.line.color.rgb = border
        pic.line.width = Pt(0.75)
    return px, py, dw, dh


def add_table(slide, x, y, w, h, rows, col_widths, font_size=10, header_size=10,
              header_fill=NAVY, header_color=WHITE, zebra=True, row_height=None,
              bold_col0=False, status_map=None, valign=MSO_ANCHOR.MIDDLE,
              pad=0.055):
    """rows: list of rows; cells are str or dict(text,color,bold,size,fill)."""
    nrows, ncols = len(rows), len(rows[0])
    total_w = sum(col_widths)
    shape = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(h))
    table = shape.table
    tblPr = table._tbl.tblPr
    # kill banding defaults from the built-in style so our fills apply cleanly
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "0")
    for ci, cw in enumerate(col_widths):
        table.columns[ci].width = Inches(w * cw / total_w)
    if row_height:
        for ri, rh in enumerate(row_height):
            table.rows[ri].height = Inches(rh)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.margin_left = cell.margin_right = Inches(pad)
            cell.margin_top = cell.margin_bottom = Inches(0.025)
            cell.vertical_anchor = valign
            if isinstance(val, dict):
                txt = val.get("text", "")
                color = val.get("color", header_color if ri == 0 else INK)
                bold = val.get("bold", ri == 0 or (bold_col0 and ci == 0))
                size = val.get("size", header_size if ri == 0 else font_size)
                fill = val.get("fill")
            else:
                txt = str(val)
                color = header_color if ri == 0 else (NAVY if (bold_col0 and ci == 0) else INK)
                bold = (ri == 0) or (bold_col0 and ci == 0)
                size = header_size if ri == 0 else font_size
                fill = None
            if fill is None:
                if ri == 0:
                    fill = header_fill
                elif status_map and ci in status_map and txt.strip() in status_map._status:
                    fill = status_map[txt.strip()]
                elif zebra and ri % 2 == 0:
                    fill = LIGHT
                else:
                    fill = WHITE
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = txt
            _style_run(run, size, color, bold, False, FONT_BODY if ri > 0 else FONT_HEAD)
            _set_east_asian(run, FONT_BODY)
    return table


class StatusColors(dict):
    _status = set()

    def __init__(self, mapping):
        super().__init__(mapping)
        self._status = set(mapping.keys())


STATUS = StatusColors({"PASS": GREEN_BG, "ĐẠT": GREEN_BG, "DONE": GREEN_BG,
                       "201": GREEN_BG, "200": GREEN_BG,
                       "409": AMBER_BG, "400": AMBER_BG, "403": AMBER_BG})


def header(slide, kicker, title, num, total=DECK_TOTAL, dark=False, title_size=25,
           kicker_color=None):
    fg = WHITE if dark else NAVY
    sub = CYAN if dark else TEAL
    kc = kicker_color or (CYAN if dark else TEAL)
    text(slide, 0.62, 0.36, 10.8, 0.3,
         [{"text": kicker.upper(), "size": 10.5, "bold": True, "color": kc,
           "font": FONT_HEAD}], margin=0.0)
    text(slide, 0.60, 0.64, 12.1, 0.62,
         [{"text": title, "size": title_size, "bold": True, "color": fg,
           "font": FONT_HEAD}], margin=0.0)
    rect(slide, 0.62, 1.30, 1.15, 0.055, CYAN if dark else BLUE)
    footer(slide, num, total, dark=dark)


def footer(slide, num, total=DECK_TOTAL, dark=False, show_line=True):
    c = PALE if dark else MUTED
    if show_line and not dark:
        rect(slide, 0.62, 7.08, SLIDE_W - 1.24, 0.012, LINE)
    text(slide, 0.62, 7.14, 7.5, 0.24,
         [{"text": "MyPhotoX  •  Cloud Computing  •  Microsoft Azure  •  12/2026",
           "size": 8.5, "color": c}], margin=0.0, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, SLIDE_W - 1.75, 7.14, 1.13, 0.24,
         [{"text": f"{num:02d} / {total:02d}", "size": 8.5, "bold": True,
           "color": WHITE if dark else NAVY, "align": PP_ALIGN.RIGHT}],
         margin=0.0, anchor=MSO_ANCHOR.MIDDLE)


def notes(slide, text_value):
    slide.notes_slide.notes_text_frame.text = text_value


def kpi_row(slide, y, items, x=0.62, w=12.09, h=0.92, gap=0.14, dark=False,
            value_size=20, label_size=8.8, accent=CYAN):
    n = len(items)
    cw = (w - gap * (n - 1)) / n
    for i, (val, label) in enumerate(items):
        cx = x + i * (cw + gap)
        if dark:
            rect(slide, cx, y, cw, h, NAVY_SOFT, RGBColor(0x1E, 0x3A, 0x5A), radius=0.08)
            rect(slide, cx, y, cw, 0.045, accent)
            vc, lc = WHITE, PALE
        else:
            rect(slide, cx, y, cw, h, WHITE, BORDER, radius=0.08)
            rect(slide, cx, y, 0.05, h, accent, radius=0.5)
            vc, lc = NAVY, MUTED
        text(slide, cx + 0.15, y + 0.10, cw - 0.25, 0.40,
             [{"text": val, "size": value_size, "bold": True, "color": vc, "font": FONT_HEAD}],
             margin=0.0)
        text(slide, cx + 0.15, y + 0.52, cw - 0.25, 0.32,
             [{"text": label, "size": label_size, "color": lc}], margin=0.0)
