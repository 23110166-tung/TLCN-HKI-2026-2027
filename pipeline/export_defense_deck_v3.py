# -*- coding: utf-8 -*-
"""
Tạo bộ Slide Bảo vệ Tiểu luận Chuyên ngành AI phiên bản v3 (Thiết kế hiện đại chuẩn Hội đồng):
    HCMUTE_DocAI_Bao_Ve_TLCN-v3.pptx (18 slide 16:9 + Speaker Notes đầy đủ)

Khắc phục triệt để toàn bộ lỗi thị giác của bản v2:
- Bo góc sắc gọn hiện đại (adjustments[0] = 0.035), bỏ hoàn toàn thẻ bo tròn kiểu "viên thuốc".
- Tiêu đề 1 dòng gọn gàng, khoảng cách chuẩn -> 0% lỗi chữ đè đường kẻ ngang.
- Toàn bộ thẻ căn lề trên (MSO_ANCHOR.TOP) có thanh nhấn màu và lề đệm đều đặn.
- Trang bìa (Slide 1) & Trang Cảm ơn (Slide 18) nền xanh Navy HCMUTE sang trọng, không ngắt chữ lẻ.
- Pipeline 5 tầng (Slide 4) có số thứ tự 01–05, mũi tên nối trực quan và đúng tên tệp inference_engine.py.
- Tự động tính tỷ lệ khung hình (PIL) khi chèn toàn bộ biểu đồ và ảnh chụp app.py thật -> không méo, không cắt góc.
"""

import os
import sys
import shutil
from PIL import Image

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
VIETOCR_DIR = os.path.join(BASE_DIR, "HCMUTE_VietOCR_Finetuned_Artifacts")
DEMO_DIR = os.path.join(BASE_DIR, "HCMUTE_DocAI_Demo_Package")

OUT_V3 = os.path.join(BASE_DIR, "HCMUTE_DocAI_Bao_Ve_TLCN-v3.pptx")
OUT_MAIN = os.path.join(BASE_DIR, "Slide_Bao_Ve_TLCN_Hoi_Dong.pptx")

# Verified charts & real app.py screenshots
IMG_CURVES = os.path.join(ART_DIR, "training_results_curves.png")
IMG_DA = os.path.join(ART_DIR, "domain_adaptation_comparison_chart.png")
IMG_VIETOCR = os.path.join(VIETOCR_DIR, "vietocr_comparison_chart.png")
IMG_FIELDS = os.path.join(ART_DIR, "week7_field_accuracy_3tiers.png")
IMG_TIERS = os.path.join(ART_DIR, "week7_verdict_3tiers_overview.png")
IMG_HITL = os.path.join(ART_DIR, "week8_hitl_90trials_analysis.png")
IMG_APP_T10 = os.path.join(ART_DIR, "app_screenshot_t10_transcript.png")
IMG_APP_TAB1 = os.path.join(ART_DIR, "app_screenshot_tab1_layout.png")
IMG_APP_TAB2 = os.path.join(ART_DIR, "app_screenshot_tab2_entities.png")

# Modern Executive Palette
FONT_NAME = "Segoe UI"
NAVY_DEEP = RGBColor(0x0B, 0x1F, 0x3B)
NAVY = RGBColor(0x1B, 0x36, 0x5D)
BLUE = RGBColor(0x25, 0x63, 0xEB)
SKY = RGBColor(0x38, 0xBD, 0xF8)
TEAL = RGBColor(0x0D, 0x94, 0x88)
GREEN = RGBColor(0x15, 0x80, 0x3D)
AMBER = RGBColor(0xD9, 0x77, 0x06)
RED = RGBColor(0xDC, 0x26, 0x26)
BG_CANVAS = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
SOFT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
SOFT_GREEN = RGBColor(0xF0, 0xFD, 0xF4)
SOFT_AMBER = RGBColor(0xFF, 0xFB, 0xEB)
BORDER = RGBColor(0xD8, 0xE2, 0xEE)
TEXT_MAIN = RGBColor(0x1E, 0x29, 0x3B)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
TEXT_LIGHT = RGBColor(0x94, 0xA3, 0xB8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

TOTAL_SLIDES = 19


def _set_bg(slide, color):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color


def _set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def _rounded_rect(slide, left, top, width, height, fill_color, border_color=BORDER, border_pt=0.85, radius=0.035):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color is not None:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def _rect(slide, left, top, width, height, fill_color, border_color=None, border_pt=0.75):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color is not None:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def _add_header(slide, section_kicker, title_text, page_num):
    _set_bg(slide, BG_CANVAS)
    # Thin navy brand bar at very top
    _rect(slide, 0, 0, 13.333, 0.08, NAVY_DEEP)

    # Kicker
    tk = slide.shapes.add_textbox(Inches(0.55), Inches(0.18), Inches(11.8), Inches(0.24))
    tfk = tk.text_frame
    tfk.margin_left = tfk.margin_top = tfk.margin_right = tfk.margin_bottom = 0
    pk = tfk.paragraphs[0]
    pk.text = section_kicker.upper()
    pk.font.name = FONT_NAME
    pk.font.size = Pt(9.5)
    pk.font.bold = True
    pk.font.color.rgb = BLUE

    # Single-line crisp Title
    tt = slide.shapes.add_textbox(Inches(0.55), Inches(0.43), Inches(12.23), Inches(0.48))
    tft = tt.text_frame
    tft.word_wrap = True
    tft.margin_left = tft.margin_top = tft.margin_right = tft.margin_bottom = 0
    pt = tft.paragraphs[0]
    pt.text = title_text
    pt.font.name = FONT_NAME
    pt.font.size = Pt(22.5)
    pt.font.bold = True
    pt.font.color.rgb = NAVY_DEEP

    # Clean 2-tone divider line at y = 0.98 (strictly below single-line title!)
    _rect(slide, 0.55, 0.98, 2.20, 0.035, BLUE)
    _rect(slide, 2.75, 0.995, 10.03, 0.015, BORDER)

    # Clean Footer at y = 7.12
    _rect(slide, 0.55, 7.06, 12.23, 0.012, BORDER)
    tf_l = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(10.0), Inches(0.26)).text_frame
    tf_l.margin_left = tf_l.margin_top = tf_l.margin_right = tf_l.margin_bottom = 0
    pl = tf_l.paragraphs[0]
    pl.text = "HCMUTE DocAI  •  Bảo vệ Tiểu luận chuyên ngành AI (HKI 2026–2027)  •  GVHD: TS. Bùi Mạnh Quân"
    pl.font.name = FONT_NAME
    pl.font.size = Pt(8.8)
    pl.font.color.rgb = TEXT_LIGHT

    tf_r = slide.shapes.add_textbox(Inches(11.6), Inches(7.12), Inches(1.18), Inches(0.26)).text_frame
    tf_r.margin_left = tf_r.margin_top = tf_r.margin_right = tf_r.margin_bottom = 0
    pr = tf_r.paragraphs[0]
    pr.text = f"{page_num:02d} / {TOTAL_SLIDES:02d}"
    pr.alignment = PP_ALIGN.RIGHT
    pr.font.name = FONT_NAME
    pr.font.size = Pt(9.2)
    pr.font.bold = True
    pr.font.color.rgb = NAVY


def _add_card(slide, left, top, width, height, title, items, accent=BLUE, badge_text=None, body_size=11.0, fill=CARD_BG, title_size=13.0):
    """Modern crisp card with thin top accent bar, optional badge, and top-aligned rich bullets."""
    _rounded_rect(slide, left, top, width, height, fill, border_color=BORDER, border_pt=0.85, radius=0.03)
    # Top accent bar inset slightly so it looks razor sharp
    _rect(slide, left + 0.02, top + 0.01, width - 0.04, 0.065, accent)

    curr_y = top + 0.16
    if badge_text:
        tb_b = slide.shapes.add_textbox(Inches(left + 0.20), Inches(curr_y), Inches(width - 0.40), Inches(0.24))
        tf_b = tb_b.text_frame
        tf_b.margin_left = tf_b.margin_top = tf_b.margin_right = tf_b.margin_bottom = 0
        pb = tf_b.paragraphs[0]
        pb.text = badge_text.upper()
        pb.font.name = FONT_NAME
        pb.font.size = Pt(8.8)
        pb.font.bold = True
        pb.font.color.rgb = accent
        curr_y += 0.24

    tb = slide.shapes.add_textbox(Inches(left + 0.20), Inches(curr_y), Inches(width - 0.40), Inches(height - (curr_y - top) - 0.14))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_NAME
    p0.font.size = Pt(title_size)
    p0.font.bold = True
    p0.font.color.rgb = NAVY_DEEP
    p0.space_after = Pt(8)

    for it in items:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        p.line_spacing = 1.18
        if isinstance(it, tuple):
            lead, rest = it
            r_dot = p.add_run()
            r_dot.text = "▪  "
            r_dot.font.name = FONT_NAME
            r_dot.font.size = Pt(body_size)
            r_dot.font.bold = True
            r_dot.font.color.rgb = accent

            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT_NAME
            r1.font.size = Pt(body_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY_DEEP

            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_NAME
            r2.font.size = Pt(body_size)
            r2.font.color.rgb = TEXT_MAIN
        else:
            r_dot = p.add_run()
            r_dot.text = "▪  "
            r_dot.font.name = FONT_NAME
            r_dot.font.size = Pt(body_size)
            r_dot.font.bold = True
            r_dot.font.color.rgb = accent

            r2 = p.add_run()
            r2.text = it
            r2.font.name = FONT_NAME
            r2.font.size = Pt(body_size)
            r2.font.color.rgb = TEXT_MAIN


def _add_kpi_card(slide, left, top, width, height, big_value, label, sublabel, accent=BLUE):
    _rounded_rect(slide, left, top, width, height, CARD_BG, border_color=BORDER, border_pt=0.85, radius=0.05)
    _rect(slide, left + 0.02, top + 0.01, width - 0.04, 0.06, accent)

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.15), Inches(width - 0.32), Inches(height - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = big_value
    p1.font.name = FONT_NAME
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_after = Pt(2)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label.upper()
    p2.font.name = FONT_NAME
    p2.font.size = Pt(10.0)
    p2.font.bold = True
    p2.font.color.rgb = NAVY_DEEP
    p2.space_after = Pt(2)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.text = sublabel
    p3.font.name = FONT_NAME
    p3.font.size = Pt(9.2)
    p3.font.color.rgb = TEXT_MUTED


def _add_fitted_image_card(slide, img_path, left, top, width, height, caption=None):
    """Frame an image cleanly inside a crisp white card, preserving exact aspect ratio."""
    _rounded_rect(slide, left, top, width, height, CARD_BG, border_color=BORDER, border_pt=0.85, radius=0.025)
    if not os.path.exists(img_path):
        return
    cap_h = 0.28 if caption else 0.0
    pad = 0.10
    box_w = width - 2 * pad
    box_h = height - 2 * pad - cap_h

    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / float(ih)
    if box_w / box_h > aspect:
        draw_h = box_h
        draw_w = draw_h * aspect
    else:
        draw_w = box_w
        draw_h = draw_w / aspect

    img_x = left + pad + (box_w - draw_w) / 2.0
    img_y = top + pad + (box_h - draw_h) / 2.0
    slide.shapes.add_picture(img_path, Inches(img_x), Inches(img_y), width=Inches(draw_w), height=Inches(draw_h))

    if caption:
        tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + height - cap_h - 0.02), Inches(width - 0.24), Inches(cap_h))
        tf = tb.text_frame
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = caption
        p.font.name = FONT_NAME
        p.font.size = Pt(8.8)
        p.font.italic = True
        p.font.color.rgb = TEXT_MUTED


def _add_styled_table(slide, left, top, width, height, headers, rows, col_widths, highlight_col=None, font_size=10.5):
    tbl_sh = slide.shapes.add_table(1 + len(rows), len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_sh.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    # Header
    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY_DEEP
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = htxt
        p.alignment = PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT
        p.font.name = FONT_NAME
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for ri, rdata in enumerate(rows):
        bg = CARD_BG if ri % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT
            p.font.name = FONT_NAME
            p.font.size = Pt(font_size)
            is_hl = (highlight_col is not None and ci == highlight_col)
            p.font.bold = is_hl or (ci == 0)
            p.font.color.rgb = GREEN if is_hl else (NAVY_DEEP if ci == 0 else TEXT_MAIN)


def build_v3_deck(output_path=OUT_V3):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TRANG BÌA (DEEP HCMUTE NAVY — PRESTIGIOUS & BALANCED)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, NAVY_DEEP)
    # Geometric modern accents
    _rect(s1, 0, 0, 0.28, 7.5, BLUE)
    _rect(s1, 0.28, 0, 0.06, 7.5, SKY)
    _rect(s1, 0.34, 6.72, 12.993, 0.78, RGBColor(0x11, 0x2B, 0x52))

    # Top University Banner
    tb_u = s1.shapes.add_textbox(Inches(0.85), Inches(0.58), Inches(11.6), Inches(0.75))
    tf_u = tb_u.text_frame
    tf_u.word_wrap = True
    p_u1 = tf_u.paragraphs[0]
    p_u1.text = "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP. HỒ CHÍ MINH (HCMUTE)"
    p_u1.font.name = FONT_NAME
    p_u1.font.size = Pt(13.5)
    p_u1.font.bold = True
    p_u1.font.color.rgb = WHITE
    p_u2 = tf_u.add_paragraph()
    p_u2.text = "Khoa Công nghệ Thông tin  •  Bộ môn Trí tuệ Nhân tạo  •  Học kỳ I, năm học 2026–2027"
    p_u2.font.name = FONT_NAME
    p_u2.font.size = Pt(11.5)
    p_u2.font.color.rgb = SKY
    p_u2.space_before = Pt(3)

    # Pill tag
    pill = _rounded_rect(s1, 0.85, 1.58, 4.15, 0.38, BLUE, border_color=None, radius=0.45)
    tp = pill.text_frame.paragraphs[0]
    tp.alignment = PP_ALIGN.CENTER
    tp.text = "BÁO CÁO BẢO VỆ TIỂU LUẬN CHUYÊN NGÀNH AI"
    tp.font.name = FONT_NAME
    tp.font.size = Pt(10.5)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    # Main Title (explicit balanced line breaks — ZERO orphaned words!)
    tb_t = s1.shapes.add_textbox(Inches(0.85), Inches(2.15), Inches(11.7), Inches(1.85))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ\nthông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu"
    pt.font.name = FONT_NAME
    pt.font.size = Pt(28)
    pt.font.bold = True
    pt.font.color.rgb = WHITE
    pt.line_spacing = 1.18

    psub = tf_t.add_paragraph()
    psub.text = "HCMUTE DocAI: Kết hợp YOLOv11n Domain Adaptation, VietOCR Fine-tuned, Rule Engine tất định và Human-in-the-Loop"
    psub.font.name = FONT_NAME
    psub.font.size = Pt(14.5)
    psub.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)
    psub.space_before = Pt(12)

    # Info card on dark surface
    _rounded_rect(s1, 0.85, 4.55, 11.65, 1.72, RGBColor(0x13, 0x2D, 0x54), border_color=RGBColor(0x2B, 0x4C, 0x7E), border_pt=1.0, radius=0.04)
    tb_i = s1.shapes.add_textbox(Inches(1.15), Inches(4.78), Inches(11.1), Inches(1.30))
    tf_i = tb_i.text_frame
    tf_i.word_wrap = True
    p_gv = tf_i.paragraphs[0]
    r_g1 = p_gv.add_run()
    r_g1.text = "Giảng viên hướng dẫn:  "
    r_g1.font.name = FONT_NAME
    r_g1.font.size = Pt(13)
    r_g1.font.color.rgb = SKY
    r_g2 = p_gv.add_run()
    r_g2.text = "TS. Bùi Mạnh Quân"
    r_g2.font.name = FONT_NAME
    r_g2.font.size = Pt(13.5)
    r_g2.font.bold = True
    r_g2.font.color.rgb = WHITE
    p_gv.space_after = Pt(10)

    p_sv = tf_i.add_paragraph()
    r_s1 = p_sv.add_run()
    r_s1.text = "Sinh viên thực hiện:\n"
    r_s1.font.name = FONT_NAME
    r_s1.font.size = Pt(12.5)
    r_s1.font.color.rgb = SKY
    r_s2 = p_sv.add_run()
    r_s2.text = "Nguyễn Bách Tùng (23110166 — Nhóm trưởng)    •    Nguyễn Hưng Nguyên (23110035)    •    Trần Cẩm Long (23110122)"
    r_s2.font.name = FONT_NAME
    r_s2.font.size = Pt(13)
    r_s2.font.bold = True
    r_s2.font.color.rgb = WHITE

    # Bottom highlight strip
    tb_b = s1.shapes.add_textbox(Inches(0.85), Inches(6.93), Inches(11.65), Inches(0.36))
    pb = tb_b.text_frame.paragraphs[0]
    pb.text = "10 nhóm biểu mẫu (T01–T10)   |   YOLOv11n + VietOCR   |   Rule Engine FAR 0.00%   |   90 lượt HITL (-66.11% công sức)   |   ONNX 1-Click"
    pb.font.name = FONT_NAME
    pb.font.size = Pt(11)
    pb.font.bold = True
    pb.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
    _set_notes(s1, "[Nguyễn Bách Tùng — ~30 giây]\nKính chào Quý Thầy/Cô trong Hội đồng. Giới thiệu nhóm 3 sinh viên và đề tài HCMUTE DocAI.")

    # =========================================================================
    # SLIDE 2: ĐẶT VẤN ĐỀ & 3 NÚT THẮT
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "Phần 1 • Bối cảnh & Mục tiêu  |  Nguyễn Bách Tùng", "Áp lực xử lý học vụ thủ công và 3 nút thắt cốt lõi", 2)

    cards_s2 = [
        ("01 • THỜI GIAN & CÔNG SỨC", "Hao phí nhập liệu thủ công", AMBER, [
            ("Khối lượng lớn:", "Phòng Đào tạo tiếp nhận hàng ngàn đơn mỗi kỳ thuộc 9 nhóm biểu mẫu (T01–T09) và bảng điểm (T10)."),
            ("Thao tác lặp lại:", "Chuyên viên phải đọc, nhập tay và đối chiếu từ 8 đến hơn 90 ô dữ liệu trên mỗi hồ sơ."),
            ("Đo thực tế (MANUAL):", "Mất trung bình 103–106 giây/hồ sơ, dễ quá tải cục bộ vào đợt xét điểm và tốt nghiệp."),
        ]),
        ("02 • KHOẢNG CÁCH MIỀN", "Nhiễu vật lý trên ảnh thực tế", BLUE, [
            ("Biến dạng chụp tay:", "Ảnh chụp điện thoại thường bị nghiêng phối cảnh, bóng đổ gắt và cong mép giấy."),
            ("Suy giảm OCR gốc:", "Mô hình tiền huấn luyện trên bản số sạch tụt điểm mạnh khi gặp nhiễu giấy thật."),
            ("Bảng điểm đa cột:", "Bản in A4 có cột tên môn hẹp, xuống nhiều dòng dễ gây lệch cột Tín chỉ sang Điểm số."),
        ]),
        ("03 • AN TOÀN PHÁP LÝ", "Rủi ro bỏ sót vi phạm quy chế", NAVY, [
            ("Sai sót chủ quan:", "Mắt người dễ bỏ sót lỗi MSSV thiếu chữ số, SĐT sai độ dài hoặc lệch quy đổi điểm 10↔4↔chữ."),
            ("Bằng chứng thực tế:", "Trong thực nghiệm, quy trình nhập tay bỏ sót lỗi MSSV 7 chữ số (FTEST_021) ở 2/2 lượt đo."),
            ("Mốc tên trường 01/01/2026:", "Cần rà soát nhất quán tên trường lịch sử (ĐH SPKT) và tên hiện hành (ĐH CNKT)."),
        ]),
    ]
    for i, (btxt, title, acc, items) in enumerate(cards_s2):
        _add_card(s2, 0.55 + i * 4.18, 1.28, 3.88, 5.45, title, items, accent=acc, badge_text=btxt, body_size=11.3, title_size=14.0)
    _set_notes(s2, "[Nguyễn Bách Tùng — ~45 giây]\nNêu 3 nút thắt thực tế tại Phòng Đào tạo HCMUTE: thời gian nhập tay (~105s), nhiễu ảnh thực tế và rủi ro bỏ sót quy chế.")

    # =========================================================================
    # SLIDE 3: MỤC TIÊU & 5 CÂU HỎI NGHIÊN CỨU (RQ1–RQ5)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "Phần 1 • Bối cảnh & Mục tiêu  |  Nguyễn Bách Tùng", "Mục tiêu đề tài và 5 câu hỏi nghiên cứu cốt lõi (RQ1–RQ5)", 3)

    # Objective banner
    _rounded_rect(s3, 0.55, 1.24, 12.23, 1.05, NAVY_DEEP, border_color=None, radius=0.06)
    tb_obj = s3.shapes.add_textbox(Inches(0.82), Inches(1.36), Inches(11.7), Inches(0.82))
    tf_obj = tb_obj.text_frame
    tf_obj.word_wrap = True
    po1 = tf_obj.paragraphs[0]
    po1.text = "MỤC TIÊU TỔNG QUÁT"
    po1.font.name = FONT_NAME
    po1.font.size = Pt(9.5)
    po1.font.bold = True
    po1.font.color.rgb = SKY
    po2 = tf_obj.add_paragraph()
    po2.text = "Xây dựng và kiểm chứng định lượng hệ thống HCMUTE DocAI (YOLOv11n + VietOCR + OpenCV + Rule Engine + HITL) bao phủ đủ 10 nhóm biểu mẫu học vụ (T01–T10), tối ưu triển khai cục bộ ONNX trên máy văn phòng."
    po2.font.name = FONT_NAME
    po2.font.size = Pt(12.5)
    po2.font.bold = True
    po2.font.color.rgb = WHITE
    po2.space_before = Pt(3)

    rqs = [
        ("RQ1", "Fine-tuning VietOCR", GREEN, "Mức cải thiện Exact Match và giảm CER trên 867 mẫu dòng chữ học vụ HCMUTE so với bản gốc?"),
        ("RQ2", "YOLOv11n Adaptation", BLUE, "Hiệu quả huấn luyện thích nghi miền 2 giai đoạn tăng mAP@0.5 và Recall trên ảnh camera thực tế?"),
        ("RQ3", "Kiểm thử mù 3 tầng", TEAL, "Năng lực tổng quát hóa trên tài liệu số, bản mô phỏng quét nhẹ và ảnh chụp tay thực địa?"),
        ("RQ4", "Rule Engine & HITL", AMBER, "Độ an toàn FAR = 0.00% trên 60 ca biên và mức giảm công sức người thực tế qua 90 lượt đo?"),
        ("RQ5", "Tối ưu hóa ONNX", NAVY, "Mức tăng tốc suy luận CPU/GPU, độ trung thực hộp biên và bức tranh độ trễ End-to-End?"),
    ]
    for i, (code, title, acc, desc) in enumerate(rqs):
        x = 0.55 + i * 2.50
        _rounded_rect(s3, x, 2.55, 2.28, 4.20, CARD_BG, border_color=BORDER, border_pt=0.85, radius=0.035)
        _rect(s3, x + 0.02, 2.56, 2.24, 0.07, acc)
        # Code badge
        bdg = _rounded_rect(s3, x + 0.18, 2.82, 0.78, 0.36, acc, border_color=None, radius=0.25)
        pb = bdg.text_frame.paragraphs[0]
        pb.alignment = PP_ALIGN.CENTER
        pb.text = code
        pb.font.name = FONT_NAME
        pb.font.size = Pt(11.5)
        pb.font.bold = True
        pb.font.color.rgb = WHITE

        tb = s3.shapes.add_textbox(Inches(x + 0.18), Inches(3.32), Inches(1.92), Inches(3.25))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_NAME
        p1.font.size = Pt(12.5)
        p1.font.bold = True
        p1.font.color.rgb = NAVY_DEEP
        p1.space_after = Pt(8)
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_NAME
        p2.font.size = Pt(10.8)
        p2.font.color.rgb = TEXT_MAIN
        p2.line_spacing = 1.22
    _set_notes(s3, "[Nguyễn Bách Tùng — ~45 giây]\nTrình bày mục tiêu tổng quát và 5 câu hỏi nghiên cứu RQ1–RQ5 định hướng toàn bộ thực nghiệm.")

    # =========================================================================
    # SLIDE 4: KIẾN TRÚC PIPELINE 5 TẦNG (CÓ MŨI TÊN + SỬA ĐÚNG TÊN FILE)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _add_header(s4, "Phần 1 • Kiến trúc hệ thống  |  Nguyễn Bách Tùng", "Kiến trúc tổng thể Pipeline 5 tầng: Tách bạch AI và Rule Engine", 4)

    stages = [
        ("01", "TIỀN XỬ LÝ", "document_scanner.py", NAVY, [
            "Tự động xoay EXIF",
            "Cắt 4 góc khung giấy",
            "Nắn phẳng phối cảnh",
            "Tẩy bóng Magic Color",
        ]),
        ("02", "BỐ CỤC & DẤU", "inference_engine.py\n(YOLOv11n PT/ONNX)", BLUE, [
            "Định vị 18 lớp trường",
            "Phân loại mẫu T01–T10",
            "Dấu hiệu nét chữ ký",
            "Mộc đỏ HSV + hình học",
        ]),
        ("03", "OCR & BẢNG ĐIỂM", "inference_engine.py\n(VietOCR + OpenCV)", TEAL, [
            "VGG19-BN + Transformer",
            "Cắt dòng ngang đơn",
            "Sobel X căn 10 cột điểm",
            "Chuẩn hóa mã & điểm",
        ]),
        ("04", "QUY CHẾ TẤT ĐỊNH", "rule_engine.py\n(R1x – R5x)", AMBER, [
            "Đối soát >25 mã luật",
            "Quy đổi điểm 10↔4↔chữ",
            "Chuẩn hóa mốc 01/01/2026",
            "Bật cờ chuyển HITL",
        ]),
        ("05", "WEB & HẬU KIỂM", "app.py & hitl_timer_app.py", GREEN, [
            "Giao diện 4 Tab trực quan",
            "Sửa nhanh ô cảnh báo",
            "Tái thẩm định tức thì",
            "Xuất báo cáo JSON / CSV",
        ]),
    ]
    for i, (num, stitle, fname, acc, pts) in enumerate(stages):
        x = 0.45 + i * 2.54
        _rounded_rect(s4, x, 1.32, 2.26, 4.22, CARD_BG, border_color=acc if i == 3 else BORDER, border_pt=1.5 if i == 3 else 0.85, radius=0.03)
        # Colored header band
        _rect(s4, x + 0.01, 1.33, 2.24, 0.72, acc)
        th = s4.shapes.add_textbox(Inches(x + 0.12), Inches(1.40), Inches(2.02), Inches(0.58)).text_frame
        th.word_wrap = True
        p_n = th.paragraphs[0]
        p_n.text = f"TẦNG {num}"
        p_n.font.name = FONT_NAME
        p_n.font.size = Pt(8.5)
        p_n.font.bold = True
        p_n.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
        p_t = th.add_paragraph()
        p_t.text = stitle
        p_t.font.name = FONT_NAME
        p_t.font.size = Pt(11.5)
        p_t.font.bold = True
        p_t.font.color.rgb = WHITE

        # Module filename pill
        tf_f = s4.shapes.add_textbox(Inches(x + 0.12), Inches(2.14), Inches(2.02), Inches(0.46)).text_frame
        tf_f.word_wrap = True
        pf = tf_f.paragraphs[0]
        pf.text = fname
        pf.font.name = FONT_NAME
        pf.font.size = Pt(9.0)
        pf.font.italic = True
        pf.font.bold = True
        pf.font.color.rgb = acc

        # Bullets
        tb = s4.shapes.add_textbox(Inches(x + 0.12), Inches(2.68), Inches(2.02), Inches(2.72))
        tf = tb.text_frame
        tf.word_wrap = True
        for bi, btxt in enumerate(pts):
            p = tf.paragraphs[0] if bi == 0 else tf.add_paragraph()
            p.text = f"▪ {btxt}"
            p.font.name = FONT_NAME
            p.font.size = Pt(10.3)
            p.font.color.rgb = TEXT_MAIN
            p.space_after = Pt(7)

        if i < 4:
            arr = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.30), Inches(3.25), Inches(0.20), Inches(0.28))
            arr.fill.solid()
            arr.fill.fore_color.rgb = NAVY
            arr.line.fill.background()

    # Core principle banner
    _rounded_rect(s4, 0.45, 5.82, 12.43, 0.96, NAVY_DEEP, border_color=None, radius=0.06)
    tb_p = s4.shapes.add_textbox(Inches(0.70), Inches(5.94), Inches(11.95), Inches(0.75))
    tf_p = tb_p.text_frame
    tf_p.word_wrap = True
    pp1 = tf_p.paragraphs[0]
    pp1.text = "NGUYÊN TẮC KIẾN TRÚC CỐT LÕI: TÁCH BẠCH NHẬN THỨC XÁC SUẤT (AI) KHỎI PHÁN QUYẾT TẤT ĐỊNH (RULE ENGINE)"
    pp1.font.name = FONT_NAME
    pp1.font.size = Pt(9.5)
    pp1.font.bold = True
    pp1.font.color.rgb = SKY
    pp2 = tf_p.add_paragraph()
    pp2.text = "Khi AI đọc thiếu hoặc độ tin cậy < 75% (R50), hệ thống tự động gắn cờ chuyển kiểm tra thủ công (HITL) — tuyệt đối không tự kết luận sai."
    pp2.font.name = FONT_NAME
    pp2.font.size = Pt(12)
    pp2.font.bold = True
    pp2.font.color.rgb = WHITE
    pp2.space_before = Pt(3)
    _set_notes(s4, "[Nguyễn Bách Tùng — ~1 phút]\nGiải thích luồng 5 tầng có mũi tên nối và nhấn mạnh nguyên tắc tách bạch AI xác suất khỏi Rule Engine tất định.")

    # =========================================================================
    # SLIDE 5: DỮ LIỆU & CHỐNG RÒ RỈ 3 TẦNG
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "Phần 1 • Dữ liệu & Kiểm soát rò rỉ  |  Nguyễn Bách Tùng", "Kỷ luật phân chia dữ liệu (Zero Leakage) và kiểm thử mù 3 tầng", 5)

    _add_card(
        s5, 0.55, 1.28, 5.95, 5.45,
        "Kỷ luật phân chia dữ liệu huấn luyện",
        [
            ("Document-level Split (SHA-256):", "Chia độc lập ở cấp độ văn bản, 0 trùng lặp mã băm giữa tập Train, Validation và Test."),
            ("Dữ liệu YOLOv11n (18 lớp):", "500 ảnh tổng hợp nền tảng (T01–T10) + 120 ảnh chụp smartphone thực tế (85 Train / 18 Val / 17 Test độc lập)."),
            ("Dữ liệu VietOCR (4.520 ảnh crop):", "Tách độc lập 3.653 mẫu Train (80.8%) và 867 mẫu Test (19.2%) chuyên miền học vụ HCMUTE."),
            ("Bảo mật PII (Nghị định 13/2023):", "100% thông tin định danh dùng dữ liệu giả lập/ẩn danh, xóa siêu dữ liệu EXIF GPS và xử lý ngoại tuyến."),
        ],
        accent=NAVY, badge_text="HUẤN LUYỆN & BẢO MẬT", body_size=11.3, title_size=14.0,
    )
    _add_card(
        s5, 6.83, 1.28, 5.95, 5.45,
        "Bộ đánh giá đầu-cuối 3 tầng (Đóng băng mã nguồn)",
        [
            ("Tầng 1 — frozen_clean (N = 30):", "Bộ hồ sơ mù hoàn toàn mới BTEST_001–030 (seed 20261123, loại trừ 100% 140 MSSV / 128 tên / 117 SĐT cũ), chạy đúng 1 lần duy nhất."),
            ("Tầng 2 — frozen_simscan (N = 30):", "Mô phỏng nhiễu máy quét văn phòng trên chính 30 hồ sơ mù (xoay ±1.2°, mờ nhẹ, hạt giấy, nén JPEG Q82), chạy đúng 1 lần."),
            ("Tầng 3 — real_scanned (N = 30):", "Tập stress-test thực địa trên 30 tờ giấy in thật chụp camera cầm tay (FTEST_001–030) để đo khoảng cách miền thực tế."),
            ("Kỷ luật khoa học:", "Không chỉnh sửa ngược mã nguồn sau khi mở kết quả tập mù BTEST."),
        ],
        accent=BLUE, badge_text="KIỂM THỬ MÙ ĐỘC LẬP", body_size=11.3, title_size=14.0,
    )
    _set_notes(s5, "[Nguyễn Bách Tùng — ~1 phút]\nTrình bày kỷ luật Document-level Split chống rò rỉ dữ liệu và bộ đánh giá 3 tầng đóng băng mã nguồn.")

    # =========================================================================
    # SLIDE 6: TIỀN XỬ LÝ CAMSCANNER & SOBEL X (CÓ ẢNH APP THẬT T10)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _add_header(s6, "Phần 1 • Thị giác máy tính bổ trợ  |  Nguyễn Bách Tùng", "Tiền xử lý kiểu CamScanner và căn cột bảng điểm tự động (Sobel X)", 6)

    _add_card(
        s6, 0.55, 1.28, 4.95, 5.45,
        "Thị giác cổ điển hỗ trợ học sâu",
        [
            ("Auto Document Scanner:", "Tự động xoay EXIF, dò 4 góc trang giấy, nắn phẳng phối cảnh 4 điểm và tẩy bóng đổ Magic Color."),
            ("Bảo toàn dấu hiệu pháp lý:", "Giữ nguyên kênh màu đỏ mộc tròn (HSV + hình học) và mực xanh chữ ký → đạt 27/27 (100%) ở Tầng 1–2."),
            ("Căn cột bảng điểm Sobel X:", "Lọc đạo hàm dọc Sobel X + MORPH_OPEN định vị đúng 11 vạch chia 10 cột trên khổ A4."),
            ("Kết quả thực tế (FTEST_028–030):", "Khử triệt để lỗi lệch cột Tín chỉ sang Điểm; khớp điểm 84.8%–96.2% và 0% suy giảm trên ảnh Portal."),
        ],
        accent=TEAL, badge_text="OPENCV PRE-PROCESSING", body_size=11.0, title_size=13.5,
    )
    _add_fitted_image_card(
        s6, IMG_APP_T10, 5.72, 1.28, 7.06, 5.45,
        caption="Minh họa trực tiếp trên Web App (app.py): Phát hiện bố cục & căn cột tự động trên bảng điểm T10 (Compliance 100%, 0 lỗi)"
    )
    _set_notes(s6, "[Nguyễn Bách Tùng — ~1 phút]\nGiải thích tiền xử lý CamScanner, bảo toàn kênh màu đỏ/xanh và thuật toán Sobel X căn 10 cột bảng điểm. Chuyển lời sang Nguyễn Hưng Nguyên.")

    # =========================================================================
    # SLIDE 7: HUẤN LUYỆN HỌC SÂU 1/2 — YOLOv11n
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    _add_header(s7, "Phần 2 • Huấn luyện Học sâu (1/2)  |  Nguyễn Hưng Nguyên", "Huấn luyện YOLOv11n: Thích nghi miền 2 giai đoạn trên GPU T4", 7)

    _add_card(
        s7, 0.55, 1.28, 4.75, 5.45,
        "Chiến lược huấn luyện 2 giai đoạn",
        [
            ("Giai đoạn 1 — Huấn luyện nền (1024px):", "Khởi tạo từ yolo11n.pt (đối chứng yolov8n), 50 epochs, batch = 16, AdamW (lr0 = 0.001), patience = 12 trên 500 ảnh chuẩn."),
            ("Giai đoạn 2 — Thích nghi miền (1280px):", "Nâng độ phân giải lên 1280px để giữ sắc nét các ô nhỏ (điểm, tín chỉ, MSSV); 50 epochs, batch = 8, AdamW (lr0 = 0.0008, lrf = 0.01)."),
            ("Tăng cường dữ liệu cho văn bản:", "Giới hạn góc xoay degrees = 4.0° và hạ mosaic = 0.3 nhằm bảo toàn nguyên vẹn cấu trúc hàng/cột."),
            ("Hội tụ ổn định:", "Cả 3 hàm mất mát box_loss, cls_loss, dfl_loss giảm mượt và mAP hội tụ đều không quá khớp."),
        ],
        accent=NAVY, badge_text="KAGGLE GPU TESLA T4", body_size=10.8, title_size=13.5,
    )
    _add_fitted_image_card(
        s7, IMG_CURVES, 5.52, 1.28, 7.26, 5.45,
        caption="Hình 3.3: Đường cong hội tụ hàm mất mát (box / cls / dfl) và Precision / Recall / mAP qua 50 epochs"
    )
    _set_notes(s7, "[Nguyễn Hưng Nguyên — ~1 phút 15 giây]\nTrình bày chiến lược huấn luyện 2 giai đoạn YOLOv11n (1024px → 1280px, AdamW, mosaic=0.3, degrees=4.0) và chỉ ra đường cong hội tụ ổn định.")

    # =========================================================================
    # SLIDE 8: KẾT QUẢ YOLOv11n DOMAIN ADAPTATION (RQ2)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    _add_header(s8, "Phần 2 • Kết quả Học sâu (RQ2)  |  Nguyễn Hưng Nguyên", "YOLOv11n Domain Adaptation: mAP@0.5 tăng gấp 3.30× trên ảnh thực", 8)

    _add_kpi_card(s8, 0.55, 1.22, 3.88, 1.38, "34.72%", "mAP@0.5 (Gấp 3.30×)", "Baseline 10.53% → 34.72% (+24.19%)", accent=GREEN)
    _add_kpi_card(s8, 4.72, 1.22, 3.88, 1.38, "34.11%", "Recall (Gấp 2.29×)", "Baseline 14.89% → 34.11% (+19.22%)", accent=BLUE)
    _add_kpi_card(s8, 8.90, 1.22, 3.88, 1.38, "12.22%", "mAP@0.5:0.95 (Gấp 4.59×)", "Baseline 2.66% → 12.22% (+9.56%)", accent=NAVY)

    _add_styled_table(
        s8, 0.55, 2.82, 5.55, 2.65,
        headers=["Chỉ số (N = 17 camera)", "Baseline", "Domain-Adapted", "Mức tăng (Δ)"],
        rows=[
            ["mAP@0.5", "10.53%", "34.72%", "+24.19% (3.30×)"],
            ["Recall", "14.89%", "34.11%", "+19.22% (2.29×)"],
            ["Precision", "29.19%", "40.48%", "+11.29% (1.39×)"],
            ["mAP@0.5:0.95", "2.66%", "12.22%", "+9.56% (4.59×)"],
        ],
        col_widths=[1.85, 1.00, 1.25, 1.45],
        highlight_col=3,
        font_size=10.2,
    )
    # Compact methodological note below table
    _rounded_rect(s8, 0.55, 5.64, 5.55, 1.15, SOFT_BLUE, border_color=BORDER, border_pt=0.85, radius=0.04)
    tn8 = s8.shapes.add_textbox(Inches(0.72), Inches(5.74), Inches(5.22), Inches(0.95)).text_frame
    tn8.word_wrap = True
    p8 = tn8.paragraphs[0]
    p8.text = "Phân tích 18 lớp: các trường định danh cốt lõi đạt cao (faculty 65.9%, dob 63.8%, major 63.7%, student_name 59.4%, student_id 48.2%); các ô bảng siêu nhỏ (credits 1.7%, score 3.4%) được bổ trợ hoàn hảo bởi căn lưới Sobel X."
    p8.font.name = FONT_NAME
    p8.font.size = Pt(9.8)
    p8.font.color.rgb = TEXT_MAIN
    p8.line_spacing = 1.18

    _add_fitted_image_card(s8, IMG_DA, 6.32, 2.82, 6.46, 3.97, caption="Hình 3.2: So sánh Zero-shot Baseline vs Domain-Adapted (N = 17, Zero Leakage)")
    _set_notes(s8, "[Nguyễn Hưng Nguyên — ~1 phút]\nTrả lời RQ2: mAP@0.5 tăng gấp 3.30× (+24.19%) và giải thích vì sao các ô bảng rất nhỏ cần kết hợp căn lưới OpenCV.")

    # =========================================================================
    # SLIDE 9: HUẤN LUYỆN HỌC SÂU 2/2 — VIETOCR (RQ1)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    _add_header(s9, "Phần 2 • Huấn luyện Học sâu (2/2 — RQ1)  |  Nguyễn Hưng Nguyên", "Fine-tuning VietOCR VGG-Transformer: Exact Match tăng +18.11%", 9)

    _add_kpi_card(s9, 0.55, 1.22, 3.88, 1.38, "69.78%", "Exact Match (+18.11%)", "51.67% → 69.78% (448 → 605 / 867 mẫu)", accent=GREEN)
    _add_kpi_card(s9, 4.72, 1.22, 3.88, 1.38, "42.98%", "Tỷ lệ lỗi ký tự CER (-7.64%)", "50.62% → 42.98% (Giảm lỗi dấu tiếng Việt)", accent=BLUE)
    _add_kpi_card(s9, 8.90, 1.22, 3.88, 1.38, "12.000", "Iterations (OneCycleLR)", "max_lr = 1e-4, batch = 32 | valid acc 85.53%", accent=NAVY)

    _add_card(
        s9, 0.55, 2.82, 4.85, 3.97,
        "Kiến trúc & Phân tích RQ1 (867 mẫu test)",
        [
            ("Kiến trúc VGG19-BN + Transformer:", "Trích xuất nét chữ bằng CNN và giải mã tiếng Việt có dấu theo ngữ cảnh bằng Multi-Head Attention."),
            ("Hội tụ mượt (train_vietocr.log):", "Train loss giảm 1.274 → 0.500; checkpoint tốt nhất đạt valid loss 0.630 (acc_per_char = 87.34%)."),
            ("Bước nhảy Exact Match (+157 mẫu):", "Nhận diện đúng tuyệt đối các chuỗi khóa (MSSV, mã môn, điểm số) cho Rule Engine."),
            ("Giải trình WER (+0.64%):", "47.46% → 48.10% do tách/gộp dấu cách ở tên môn dài, không ảnh hưởng các trường khóa ngắn."),
        ],
        accent=GREEN, body_size=10.3, title_size=12.8,
    )
    _add_fitted_image_card(s9, IMG_VIETOCR, 5.62, 2.82, 7.16, 3.97, caption="Hình 3.1: Đối chứng Exact Match, CER và WER trước và sau Fine-tuning trên 867 mẫu test")
    _set_notes(s9, "[Nguyễn Hưng Nguyên — ~1 phút 15 giây]\nTrả lời RQ1: fine-tuning VietOCR 12.000 iters nâng Exact Match +18.11% (+157 mẫu đúng tuyệt đối) và giảm CER -7.64%.")

    # =========================================================================
    # SLIDE 10: KIỂM THỬ MÙ 3 TẦNG (RQ3)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    _add_header(s10, "Phần 2 • Kiểm thử mù đầu-cuối (RQ3)  |  Nguyễn Hưng Nguyên", "Kiểm thử mù 3 tầng: Bền vững cao trên bản quét mô phỏng", 10)

    _add_kpi_card(s10, 0.55, 1.22, 3.88, 1.38, "75.14%", "Tầng 1: frozen_clean (BTEST)", "Cấp trường 529/704 ô  •  20/30 pre-HITL", accent=GREEN)
    _add_kpi_card(s10, 4.72, 1.22, 3.88, 1.38, "73.86%", "Tầng 2: frozen_simscan (BTEST)", "520/704 ô (chỉ giảm -1.28%)  •  18/30 pre-HITL", accent=BLUE)
    _add_kpi_card(s10, 8.90, 1.22, 3.88, 1.38, "52.15%", "Tầng 3: real_scanned (FTEST)", "376/721 ô  •  Stress-test camera cầm tay", accent=AMBER)

    _add_card(
        s10, 0.55, 2.82, 4.85, 3.97,
        "Điểm sáng trên bộ mù 1 lần chạy",
        [
            ("Chịu nhiễu quét rất tốt:", "Suy giảm giữa tài liệu số (Tầng 1) và mô phỏng quét nhẹ ±1.2° (Tầng 2) chỉ -1.28% ở cấp trường."),
            ("Kỷ luật đóng băng tuyệt đối:", "Sinh mới BTEST_001–030 (seed 20261123), chạy đúng 1 lần; các bản vá hậu kiểm v2.7 được báo cáo tách biệt ở Slide 16."),
            ("Ghi chú cách chấm T04/T05:", "File chấm mù đếm lặp 2 cột mã môn giống nhau (cũ/mới) trên T04/T05 nên chỉ số mã môn 71% là mức bảo thủ."),
        ],
        accent=BLUE, body_size=10.5, title_size=12.8,
    )
    _add_fitted_image_card(s10, IMG_TIERS, 5.62, 2.82, 7.16, 3.97, caption="Hình 3.5: Đối chứng tỷ lệ chính xác cấp trường và phán quyết pre-HITL trên 3 tầng (N = 30/tầng)")
    _set_notes(s10, "[Nguyễn Hưng Nguyên — ~1 phút]\nPhân tích kết quả kiểm thử mù 1 lần chạy trên BTEST_001–030 (Tầng 1 & Tầng 2 chỉ lệch -1.28%, chữ ký & mộc đỏ 100%).")

    # =========================================================================
    # SLIDE 11: KHOẢNG CÁCH MIỀN TẦNG 3 & QUY CHUẨN ĐẦU VÀO
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    _add_header(s11, "Phần 2 • Phân tích khoảng cách miền  |  Nguyễn Hưng Nguyên", "Khoảng cách miền Tầng 3 và phạm vi triển khai chuẩn khuyến nghị", 11)

    _add_fitted_image_card(s11, IMG_FIELDS, 0.55, 1.24, 7.45, 5.55, caption="Hình 3.4: Chi tiết độ chính xác trích xuất 8 nhóm trường trọng yếu trên cả 3 tầng đánh giá")

    _add_card(
        s11, 8.22, 1.24, 4.56, 2.68,
        "Hiệu quả Auto Scanner (Tầng 3)",
        [
            ("Cấp trường tăng 3×:", "17.48% (camera thô) → 52.15% (có scanner)."),
            ("Mộc đỏ vọt lên 100%:", "3/27 (11.1%) → 27/27 (100.0%)."),
            ("Pre-HITL tăng 4×:", "2/30 → 8/30 (26.67%), giữ FAR = 0.00%."),
        ],
        accent=AMBER, badge_text="STRESS-TEST 30 TỜ GIẤY THẬT", body_size=10.5, title_size=12.5,
    )
    _add_card(
        s11, 8.22, 4.10, 4.56, 2.69,
        "Phạm vi triển khai chuẩn khuyến nghị",
        [
            ("Đơn giấy (T01–T09):", "Quét bằng máy scan văn phòng hoặc app CamScanner / Adobe Scan (~74% cấp trường)."),
            ("Bảng điểm (T10):", "Nộp trực tiếp file PDF/ảnh xuất từ Cổng sinh viên (khớp điểm 85%–96%)."),
            ("Hậu kiểm HITL:", "Rà soát nhanh cảnh báo để chốt phán quyết an toàn."),
        ],
        accent=GREEN, badge_text="QUY CHUẨN ĐẦU VÀO", body_size=10.5, title_size=12.5, fill=SOFT_GREEN,
    )
    _set_notes(s11, "[Nguyễn Hưng Nguyên — ~45 giây]\nTrình bày khoảng cách miền trên 30 ảnh chụp tay và chốt phạm vi triển khai chuẩn cho Phòng Đào tạo. Chuyển lời sang Trần Cẩm Long.")

    # =========================================================================
    # SLIDE 12: RULE ENGINE 60 CA BIÊN & MINH BẠCH LỖI (RQ4 — 1/2)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    _add_header(s12, "Phần 3 • An toàn quy chế (RQ4 — 1/2)  |  Trần Cẩm Long", "Động cơ quy chế (Rule Engine): 60/60 ca biên, FAR = 0.00%", 12)

    _add_kpi_card(s12, 0.55, 1.22, 3.88, 1.38, "60 / 60", "Kiểm thử biên (100.00%)", "Unit test độc lập test_rule_engine_boundary.py", accent=NAVY)
    _add_kpi_card(s12, 4.72, 1.22, 3.88, 1.38, "0.00%", "FAR — Tỷ lệ lọt vi phạm", "0 / 42 ca vi phạm bị lọt (An toàn pháp lý)", accent=GREEN)
    _add_kpi_card(s12, 8.90, 1.22, 3.88, 1.38, "0.00%", "FRR — Tỷ lệ bác bỏ oan", "0 / 18 ca chuẩn bị từ chối  •  42/42 chuyển HITL", accent=BLUE)

    _add_card(
        s12, 0.55, 2.84, 5.95, 3.95,
        "Kiến trúc 5 nhóm luật tất định (R1x – R5x)",
        [
            ("R1x (Định danh & tên trường):", "MSSV 8 số bắt đầu bằng '2', SĐT 10 số, email khớp MSSV, mốc đổi tên trường 01/01/2026."),
            ("R2x (Niên đại & thời gian):", "Chặn ngày tương lai, ngày trước năm tuyển sinh, năm học/học kỳ không hợp lệ."),
            ("R3x (Tính đầy đủ pháp lý):", "Bắt đủ trường bắt buộc, số chữ ký & mộc đỏ đặc thù cho từng biểu mẫu T01–T10."),
            ("R4x & R5x (Học phần & độ tin cậy):", "Quy đổi chặt điểm 10↔4↔chữ, đối chiếu CTĐT và bật cờ HITL khi OCR < 75%."),
        ],
        accent=NAVY, badge_text="RULE_ENGINE.PY (>25 MÃ LUẬT)", body_size=10.6, title_size=13.0,
    )
    _add_card(
        s12, 6.83, 2.84, 5.95, 3.95,
        "Bóc tách minh bạch ca FAR đầu-cuối & 3 cảnh báo",
        [
            ("Ca FAR duy nhất (BTEST_011):", "Đơn T04 gài SĐT 8 số bị lọt do OCR trả rỗng nên R1A chưa kích hoạt; BTEST_020 (MSSV 7 số) bị chặn đúng INVALID."),
            ("Cảnh báo bảo thủ T03 (FTEST_009):", "OCR nhầm '@' → '0' làm rò chuỗi 'hcmute' từ email vào trường tên trường, kích hoạt [R17]/[R1B]."),
            ("Danh mục mẫu T07 (FTEST_019):", "Từ điển CTĐT mẫu chưa có 2 mã Anh văn nâng cao ENGL430437 / ENGL530537 ([R41])."),
            ("Đặc thù phôi T06:", "Đơn bản sao sổ gốc không in sẵn ô MSSV nên để trống là tự nhiên."),
        ],
        accent=AMBER, badge_text="PHÂN TÍCH LỖI TRUNG THỰC (ERROR ANALYSIS)", body_size=10.6, title_size=13.0,
    )
    _set_notes(s12, "[Trần Cẩm Long — ~1 phút]\nTrình bày Rule Engine độc lập 60/60 (FAR 0.00%) và phân tích trung thực ca BTEST_011 cùng 3 nhóm cảnh báo bảo thủ.")

    # =========================================================================
    # SLIDE 13: THỰC NGHIỆM HITL 90 LƯỢT THẬT (RQ4 — 2/2)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    _add_header(s13, "Phần 3 • Thực nghiệm HITL (RQ4 — 2/2)  |  Trần Cẩm Long", "Thực nghiệm bấm giờ HITL 90 lượt thật: Giảm 66.11% công sức", 13)

    _add_kpi_card(s13, 0.55, 1.22, 3.88, 1.38, "-66.11%", "Công sức thao tác người", "105.50s → 35.75s trung vị (-61.91% TB)", accent=GREEN)
    _add_kpi_card(s13, 4.72, 1.22, 3.88, 1.38, "98.21%", "Tự động hóa cấp trường", "1.368/1.393 ô đúng sẵn (sửa TB 0.56 ô/hồ sơ)", accent=BLUE)
    _add_kpi_card(s13, 8.90, 1.22, 3.88, 1.38, "0% FAR", "Chặn 3/3 vi phạm thật", "MANUAL bỏ sót FTEST_021 (MSSV 7 số) ở 2/2 lượt!", accent=NAVY)

    _add_card(
        s13, 0.55, 2.82, 4.55, 3.97,
        "Giao thức đối chứng (N = 3, 90 lượt)",
        [
            ("Không thiên vị (0 Memory Bias):", "3 người độc lập đo 45 lượt MANUAL vs 45 lượt AI+HITL trên 2 tập tách biệt (hitl_timer_app.py)."),
            ("Bóc tách nút thắt đồng bộ (58.5s):", "Tổng thời gian giảm 13.42% (105.71s → 91.52s) do chờ AI đồng bộ → hàng đợi bất đồng bộ sẽ xóa 58.5s chờ."),
            ("An toàn vượt trội:", "Nhập tay lọt 2/2 ca MSSV 7 số (FTEST_021), AI+HITL chặn 3/3 (0% FAR); 68.89% hồ sơ Zero-edit."),
        ],
        accent=GREEN, body_size=10.4, title_size=12.6,
    )
    _add_fitted_image_card(s13, IMG_HITL, 5.32, 2.82, 7.46, 3.97, caption="Hình 3.6: Phân rã 5 giai đoạn thời gian và trung vị theo từng người tham gia (hitl_raw_timing_logs.csv)")
    _set_notes(s13, "[Trần Cẩm Long — ~1 phút 15 giây]\nNhấn mạnh 2 phát hiện đắt giá từ 90 lượt HITL thật: giảm 66.11% công sức người (chỉ sửa 0.56 ô/hồ sơ) và AI+HITL chặn 100% lỗi FTEST_021 mà nhập tay bỏ sót 2/2.")

    # =========================================================================
    # SLIDE 14: ONNX RUNTIME & ĐỘ TRỄ END-TO-END (RQ5)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    _add_header(s14, "Phần 3 • Tối ưu hóa triển khai (RQ5)  |  Trần Cẩm Long", "ONNX Runtime: Tăng tốc 2.47× CPU, 93.7 FPS GPU & IoU 1.000", 14)

    _add_kpi_card(s14, 0.55, 1.22, 3.88, 1.38, "2.47×", "Tăng tốc YOLO trên CPU", "106.83 ms → 43.24 ms (Core i5-12500H, 640px)", accent=GREEN)
    _add_kpi_card(s14, 4.72, 1.22, 3.88, 1.38, "93.7 FPS", "Tốc độ YOLO trên GPU", "10.67 ms / ảnh (RTX 3050 Ti, 640px, 1.81×)", accent=BLUE)
    _add_kpi_card(s14, 8.90, 1.22, 3.88, 1.38, "1.000", "Mean IoU trung thực", "Khớp 98/98 hộp biên PyTorch ↔ ONNX (100%)", accent=NAVY)

    _add_styled_table(
        s14, 0.55, 2.82, 6.75, 3.97,
        headers=["Cấu hình", "Phần cứng", "PyTorch (.pt)", "ONNX (.onnx)", "Tăng tốc"],
        rows=[
            ["640 × 640", "CPU (i5-12500H)", "106.83 ms", "43.24 ms", "2.47× (23.1 FPS)"],
            ["640 × 640", "GPU (RTX 3050 Ti)", "19.36 ms", "10.67 ms", "1.81× (93.7 FPS)"],
            ["1280 × 1280", "CPU (i5-12500H)", "255.22 ms", "208.97 ms", "1.22× (4.8 FPS)"],
            ["1280 × 1280", "GPU (RTX 3050 Ti)", "20.43 ms", "29.19 ms", "0.70× (Memcpy)"],
        ],
        col_widths=[1.25, 1.65, 1.20, 1.20, 1.45],
        highlight_col=4,
        font_size=10.0,
    )
    _add_card(
        s14, 7.52, 2.82, 5.26, 3.97,
        "Độ trung thực & Độ trễ toàn quy trình",
        [
            ("Fidelity Check 100%:", "Khớp 98/98 hộp biên trên 4 mẫu đối chứng, Δconf ≤ 3×10⁻⁶, 100% phán quyết giống hệt PyTorch."),
            ("Độ trễ End-to-End (1280px):", "8.06–15.67 giây trên GPU (RTX 3050 Ti) và 28.77–80.20 giây trên CPU (i5-12500H)."),
            ("Nút thắt thực sự:", "Nằm ở chuỗi gọi tuần tự VietOCR nhiều chục dòng chữ/ô điểm (YOLO chỉ tốn < 0.65s, Rule Engine < 3 ms)."),
        ],
        accent=BLUE, badge_text="END-TO-END BENCHMARK (BATCH = 1)", body_size=10.6, title_size=12.8,
    )
    _set_notes(s14, "[Trần Cẩm Long — ~45 giây]\nTrình bày benchmark ONNX 50 lần lặp, độ trung thực 100% (IoU 1.000) và tách bạch độ trễ riêng YOLO với độ trễ toàn quy trình End-to-End.")

    # =========================================================================
    # SLIDE 15: SẢN PHẨM WEB APP & 3 KỊCH BẢN DEMO (CÓ 2 ẢNH APP THẬT)
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    _add_header(s15, "Phần 3 • Sản phẩm & Demo  |  Trần Cẩm Long", "Ứng dụng Web Streamlit 4 Tab và đóng gói 1-click ngoại tuyến", 15)

    _add_card(
        s15, 0.55, 1.24, 5.05, 5.55,
        "Giao diện Web & 3 kịch bản Live Demo",
        [
            ("4 Tab chức năng (app.py):", "Tab 1 Thẩm định trực quan • Tab 2 Hậu kiểm HITL sửa & tái kiểm tức thì • Tab 3 Chi tiết luật R1x–R5x • Tab 4 Dashboard thực nghiệm RQ1–RQ5."),
            ("Kịch bản Demo 1 (VALID):", "Đơn điểm I hợp lệ BTEST_002.png → trích xuất đầy đủ thông tin, nhận đủ chữ ký/mộc."),
            ("Kịch bản Demo 2 (INVALID):", "Đơn gài lỗi MSSV 7 số BTEST_020.png / FTEST_021.png → chặn INVALID & bật cờ HITL."),
            ("Kịch bản Demo 3 (Bảng điểm T10):", "transcript_sample_046.png / BTEST_028.png → căn cột Sobel X, xuất bảng điểm chuẩn."),
            ("Đóng gói 1-click offline:", "Chạy ngay bằng run_app.bat + run_hitl_timer.bat, kèm sẵn thư mục demo_samples/ và 66 ảnh scan sạch."),
        ],
        accent=NAVY, badge_text="HCMUTE_DOCAI_DEMO_PACKAGE.ZIP", body_size=10.3, title_size=13.0,
    )
    _add_fitted_image_card(s15, IMG_APP_TAB1, 5.82, 1.24, 6.96, 2.68, caption="Tab 1: Trực quan hóa khung phát hiện YOLOv11n trên Đơn xin nhận điểm I (T01)")
    _add_fitted_image_card(s15, IMG_APP_TAB2, 5.82, 4.10, 6.96, 2.69, caption="Tab 2: Trích xuất thực thể, chuẩn hóa tên trường, dấu hiệu chữ ký/mộc đỏ & hậu kiểm HITL")
    _set_notes(s15, "[Trần Cẩm Long — ~45 giây]\nGiới thiệu Web App 4 tab, gói 1-click run_app.bat và sẵn sàng chạy 3 kịch bản Live Demo từ thư mục demo_samples/.")

    # =========================================================================
    # SLIDE 16: CẬP NHẬT HẬU KIỂM v2.7 (POST-AUDIT PATCH — TÁCH BIỆT TẬP MÙ)
    # =========================================================================
    s16_p = prs.slides.add_slide(blank)
    _add_header(s16_p, "Phần 3 • Hậu kiểm minh bạch (Post-Audit Patch v2.7)  |  Trần Cẩm Long", "Bản vá hậu kiểm cho bản Demo — Tách biệt hoàn toàn khỏi tập mù đóng băng", 16)

    _rounded_rect(s16_p, 0.55, 1.20, 12.23, 0.72, SOFT_AMBER, border_color=AMBER, border_pt=1.0, radius=0.05)
    tb_warn = s16_p.shapes.add_textbox(Inches(0.75), Inches(1.28), Inches(11.83), Inches(0.56))
    tf_w = tb_warn.text_frame
    tf_w.word_wrap = True
    pw = tf_w.paragraphs[0]
    pw.text = "NGUYÊN TẮC TRUNG THỰC HỌC THUẬT: Số liệu kiểm thử mù (20/30 pre-HITL, 75.14% cấp trường) được GIỮ NGUYÊN theo đúng 1 lần chạy đóng băng ban đầu. Bản vá v2.7 dưới đây chỉ áp dụng cho sản phẩm Demo sau hậu kiểm (hồi quy: 23/30 sạch, 21/30 simscan, 0/2 FAR), không gọi là kiểm thử mù."
    pw.font.name = FONT_NAME
    pw.font.size = Pt(9.8)
    pw.font.bold = True
    pw.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)
    pw.line_spacing = 1.15

    patch_cards = [
        ("01 • CHỮ KÝ & MỘC (ĐỘC LẬP)", "Đối chứng không vòng tròn LEGACY vs v2.7", GREEN, [
            ("Xóa GT cố định (TB 1.07% trang):", "sig_stamp_ground_truth_boxes.json độc lập detector: bản cũ (dilate 14×7 + Hough) rớt 0%–11.1% TNR; bản v2.7 đạt 100% TNR (81/81) & chặn R32/R33 100%."),
            ("Ảnh thật + 3 tầng (Exact-Count):", "Exact-Count 100% Tầng 1–2 (27/27) & 88.9% Tầng 3b (24/27); FTEST_021_IMG_3008.jpg qua default_scanner.scan() đọc đúng MSSV 2211590, 1/1 ký & mộc."),
            ("Giới hạn trung thực:", "Vẫn là kiểm chứng nội miền trên mẫu chữ ký sẵn có — chưa thay thế tập chữ ký viết tay đa dạng độc lập."),
        ]),
        ("02 • CHỐNG FAIL-OPEN & DANH MỤC", "Không để lọt khi OCR đọc sót", BLUE, [
            ("Luật [R34] đủ 8/8 mẫu có ô SĐT:", "Áp dụng cho T01, T03–T09 (chặn BTEST_011 → HITL); không ép SĐT trên T02 vì phôi T02 không in ô SĐT."),
            ("Luật [R4C] thiếu điểm chuyển:", "Bắt buộc có điểm trên T04 & T07 → chặn BTEST_021 simscan bị sót điểm khỏi lọt VALID."),
            ("Đồng bộ Anh văn 4–5 & lưới T07:", "Thêm ENGL430437/530537 + sửa tách cột dọc T07 → BTEST_019/021 đọc đủ 5/5 điểm 10, đạt VALID 100%; unit test 60/60 + 14/14 luật mới."),
        ]),
        ("03 • TRỢ LÝ HITL & ĐỒNG BỘ UI", "Nhất quán định vị người duyệt cuối", NAVY, [
            ("Bỏ cụm 'tự động tiếp nhận':", "Đổi toàn bộ thông điệp VALID sang 'Đề xuất tiếp nhận (chờ cán bộ xác nhận cuối)' — nhất quán vai trò trợ lý HITL."),
            ("Nhắc bật Auto-Scanner & nhãn OCR:", "Cảnh báo tự động khi nạp ảnh chụp camera chưa bật CamScanner; sửa 'Nơi cấp chứng chỉ' (T07) và '&' trong tên khoa."),
            ("Minh bạch KPI & tái lập trọn gói:", "Ghi rõ '(Benchmark 90 lượt)', sửa nhãn Confidence, đọc động version PyTorch/ONNX; kèm đủ 3 tầng ảnh & script trong zip."),
        ]),
    ]
    for i, (btxt, title, acc, items) in enumerate(patch_cards):
        _add_card(s16_p, 0.55 + i * 4.18, 2.12, 3.88, 4.68, title, items, accent=acc, badge_text=btxt, body_size=9.5, title_size=12.4)
    _set_notes(s16_p, "[Trần Cẩm Long — ~50 giây]\nGiải thích minh bạch: giữ nguyên số blind test đóng băng (20/30, 75.14%) và tách riêng bản vá hậu kiểm v2.7 (hồi quy 23/30 sạch, 21/30 simscan, 0/2 FAR; kiểm chứng Negative không vòng tròn LEGACY 0–11.1% vs v2.7 100%).")

    # =========================================================================
    # SLIDE 17: TỔNG KẾT ĐỀ TÀI (5 THÀNH TỰU RQ1–RQ5)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    _add_header(s16, "Phần 3 • Tổng kết đề tài  |  Trần Cẩm Long", "Tổng kết: Chinh phục trọn vẹn 5 câu hỏi nghiên cứu (RQ1–RQ5)", 17)

    wins = [
        ("RQ1 • VietOCR", "+18.11%", "Exact Match: 51.67% → 69.78%\nCER giảm -7.64% (867 mẫu)", GREEN),
        ("RQ2 • YOLOv11n", "3.30×", "mAP@0.5: 10.53% → 34.72%\nRecall +19.22% (N = 17)", BLUE),
        ("RQ3 • Blind Test", "75.14%", "Cấp trường Tầng 1 (clean)\nTầng 2: 73.86% • Mộc đỏ 100%", TEAL),
        ("RQ4 • HITL & Rule", "0% FAR", "60/60 ca biên Rule Engine\n-66.11% công sức (90 lượt)", NAVY),
        ("RQ5 • ONNX", "2.47×", "Tăng tốc YOLO CPU (640px)\n93.7 FPS GPU • IoU 1.000", AMBER),
    ]
    for i, (kicker, big, desc, acc) in enumerate(wins):
        x = 0.55 + i * 2.50
        _rounded_rect(s16, x, 1.32, 2.28, 3.95, CARD_BG, border_color=BORDER, border_pt=0.85, radius=0.035)
        _rect(s16, x + 0.02, 1.33, 2.24, 0.08, acc)

        tb = s16.shapes.add_textbox(Inches(x + 0.14), Inches(1.62), Inches(2.00), Inches(3.45))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = kicker.upper()
        p1.font.name = FONT_NAME
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_MUTED
        p1.space_after = Pt(14)

        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = big
        p2.font.name = FONT_NAME
        p2.font.size = Pt(30)
        p2.font.bold = True
        p2.font.color.rgb = acc
        p2.space_after = Pt(14)

        p3 = tf.add_paragraph()
        p3.alignment = PP_ALIGN.CENTER
        p3.text = desc
        p3.font.name = FONT_NAME
        p3.font.size = Pt(10.2)
        p3.font.color.rgb = TEXT_MAIN
        p3.line_spacing = 1.25

    _rounded_rect(s16, 0.55, 5.58, 12.23, 1.15, NAVY_DEEP, border_color=None, radius=0.06)
    tb_c = s16.shapes.add_textbox(Inches(0.85), Inches(5.72), Inches(11.65), Inches(0.88))
    tf_c = tb_c.text_frame
    tf_c.word_wrap = True
    pc1 = tf_c.paragraphs[0]
    pc1.text = "ĐÓNG GÓP CHÍNH CỦA ĐỀ TÀI"
    pc1.font.name = FONT_NAME
    pc1.font.size = Pt(9.5)
    pc1.font.bold = True
    pc1.font.color.rgb = SKY
    pc2 = tf_c.add_paragraph()
    pc2.text = "Hoàn thiện trọn vẹn hệ thống HCMUTE DocAI cho 10 nhóm biểu mẫu học vụ (T01–T10) kèm kỷ luật đánh giá trung thực không rò rỉ dữ liệu, bằng chứng thực nghiệm HITL 90 lượt có log thô và gói triển khai 1-click sẵn sàng chuyển giao."
    pc2.font.name = FONT_NAME
    pc2.font.size = Pt(12)
    pc2.font.bold = True
    pc2.font.color.rgb = WHITE
    pc2.space_before = Pt(3)
    _set_notes(s16, "[Trần Cẩm Long — ~40 giây]\nTóm tắt 5 thành tựu định lượng nổi bật nhất tương ứng 5 câu hỏi nghiên cứu RQ1–RQ5.")

    # =========================================================================
    # SLIDE 18: HẠN CHẾ & HƯỚNG PHÁT TRIỂN (2 CỘT SẠCH SẼ)
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    _add_header(s17, "Phần 3 • Đánh giá khách quan  |  Trần Cẩm Long", "Hạn chế còn tồn tại và hướng nghiên cứu phát triển tiếp theo", 18)

    _add_card(
        s17, 0.55, 1.30, 5.95, 5.40,
        "Hạn chế thẳng thắn ghi nhận",
        [
            ("Khoảng cách miền ảnh chụp tay (Tầng 3):", "Bóng đổ gắt, cong giấy và bảng điểm ghép nhiều trang làm tỷ lệ đúng trước HITL dừng ở 8/30 (26.67%) và cấp trường 52.15%."),
            ("Độ trễ chờ AI đồng bộ còn cao:", "Trung bình 58.5 giây/hồ sơ trong phiên HITL do VietOCR xử lý tuần tự hàng chục dòng văn bản/ô điểm."),
            ("Kiểm chứng chữ ký/mộc còn nội miền:", "Bài kiểm chứng Pos+Neg v2.6 (162 lượt) dùng xóa vùng và chữ ký mẫu sẵn; trên bản in đen trắng T08, chữ ký đè trực tiếp trong mộc đen chưa tách riêng được (2/3 chữ ký)."),
            ("Giới hạn xác thực thị giác:", "Hệ thống là trợ lý tiền thẩm định có hậu kiểm (HITL), chỉ phát hiện dấu hiệu nét mực/con dấu, chưa giám định sinh trắc học thật–giả."),
        ],
        accent=AMBER, badge_text="HẠN CHẾ HIỆN TẠI", body_size=10.7, title_size=13.8, fill=SOFT_AMBER,
    )
    _add_card(
        s17, 6.83, 1.30, 5.95, 5.40,
        "Lộ trình tối ưu và mở rộng",
        [
            ("Hàng đợi bất đồng bộ & Batch VietOCR ONNX:", "Tách suy luận AI chạy nền ngay khi sinh viên nộp hồ sơ online, xóa hoàn toàn 58.5s chờ đồng bộ và hiện thực hóa >60% tăng năng suất."),
            ("Thu thập tập kiểm thử chữ ký độc lập & CamScanner:", "Thu thập đa dạng chữ ký viết tay thật, hồ sơ chưa ký thật ngoài miền và đối chứng quét thực địa bằng CamScanner/Adobe Scan."),
            ("Khảo sát Vision-Language Models cục bộ:", "Nghiên cứu tinh chỉnh LayoutLMv3 / Donut / VLM lượng tử hóa on-premise để giảm lan truyền sai số nhiều tầng."),
            ("Tích hợp Cổng Dịch vụ công HCMUTE:", "Đóng gói Docker + REST API kết nối trực tiếp CSDL đào tạo và bổ sung xác thực chữ ký sinh trắc học."),
        ],
        accent=BLUE, badge_text="HƯỚNG PHÁT TRIỂN", body_size=10.7, title_size=13.8, fill=SOFT_BLUE,
    )
    _set_notes(s17, "[Trần Cẩm Long — ~40 giây]\nNhìn nhận thẳng thắn 4 hạn chế hiện tại (sau khi đã vá lỗi biên v2.6) và trình bày lộ trình kỹ thuật tiếp theo.")

    # =========================================================================
    # SLIDE 19: TRÂN TRỌNG CẢM ƠN & HỎI ĐÁP (DEEP NAVY CLOSING)
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    _set_bg(s18, NAVY_DEEP)
    _rect(s18, 0, 0, 0.28, 7.5, BLUE)
    _rect(s18, 0.28, 0, 0.06, 7.5, SKY)

    tb18 = s18.shapes.add_textbox(Inches(1.1), Inches(2.05), Inches(11.2), Inches(3.2))
    tf18 = tb18.text_frame
    tf18.word_wrap = True
    p18_k = tf18.paragraphs[0]
    p18_k.alignment = PP_ALIGN.CENTER
    p18_k.text = "TIỂU LUẬN CHUYÊN NGÀNH TRÍ TUỆ NHÂN TẠO  •  HCMUTE DOCAI"
    p18_k.font.name = FONT_NAME
    p18_k.font.size = Pt(11.5)
    p18_k.font.bold = True
    p18_k.font.color.rgb = SKY
    p18_k.space_after = Pt(14)

    p18_t = tf18.add_paragraph()
    p18_t.alignment = PP_ALIGN.CENTER
    p18_t.text = "Trân trọng cảm ơn Quý Thầy/Cô trong Hội đồng!"
    p18_t.font.name = FONT_NAME
    p18_t.font.size = Pt(34)
    p18_t.font.bold = True
    p18_t.font.color.rgb = WHITE
    p18_t.space_after = Pt(14)

    p18_s = tf18.add_paragraph()
    p18_s.alignment = PP_ALIGN.CENTER
    p18_s.text = "Nhóm kính mong nhận được những ý kiến nhận xét, đóng góp và câu hỏi phản biện từ Quý Hội đồng."
    p18_s.font.name = FONT_NAME
    p18_s.font.size = Pt(16)
    p18_s.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)
    p18_s.space_after = Pt(32)

    p18_m = tf18.add_paragraph()
    p18_m.alignment = PP_ALIGN.CENTER
    p18_m.text = "GVHD: TS. Bùi Mạnh Quân\nNguyễn Bách Tùng (23110166)  •  Nguyễn Hưng Nguyên (23110035)  •  Trần Cẩm Long (23110122)"
    p18_m.font.name = FONT_NAME
    p18_m.font.size = Pt(13.5)
    p18_m.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    p18_m.line_spacing = 1.4
    _set_notes(s18, "[Cả nhóm]\nCảm ơn Hội đồng, sẵn sàng trả lời 12 câu hỏi phản biện và chạy Live Demo trên app.py.")

    prs.save(OUT_MAIN)
    print(f"[OK] Đã xuất bộ slide thiết kế v3 ({len(prs.slides)} slide) tại: {OUT_MAIN}")

    try:
        shutil.copy2(OUT_MAIN, output_path)
        print(f"[OK] Đã đồng bộ sang {output_path}")
    except PermissionError:
        print(f"[WARN] Bỏ qua ghi đè {output_path} do file đang được mở bởi PowerPoint (đã cập nhật đầy đủ ở {OUT_MAIN}).")

    if os.path.exists(DEMO_DIR):
        shutil.copy2(OUT_MAIN, os.path.join(DEMO_DIR, os.path.basename(OUT_MAIN)))
        try:
            shutil.copy2(OUT_MAIN, os.path.join(DEMO_DIR, os.path.basename(output_path)))
        except PermissionError:
            pass
    print(f"[OK] Đã đồng bộ sang {DEMO_DIR}")


if __name__ == "__main__":
    build_v3_deck()
