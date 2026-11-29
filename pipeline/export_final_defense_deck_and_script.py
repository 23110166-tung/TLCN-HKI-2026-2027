# -*- coding: utf-8 -*-
"""
Tạo trọn bộ tài liệu BẢO VỆ TIỂU LUẬN CHUYÊN NGÀNH TRƯỚC HỘI ĐỒNG (toàn bộ dự án HCMUTE DocAI):
1. Slide bảo vệ hội đồng PowerPoint: Slide_Bao_Ve_TLCN_Hoi_Dong.pptx (16 slide 16:9 + Speaker Notes chi tiết từng slide)
   - Bao gồm đầy đủ 2 slide chuyên sâu về HUẤN LUYỆN HỌC SÂU:
     * YOLOv11n Layout Detection & Domain Adaptation (2 giai đoạn, AdamW, imgsz=1024->1280, training_results_curves.png)
     * VietOCR (VGG-Transformer) Fine-tuning (12.000 iters, OneCycleLR max_lr=1e-4, Exact Match 51.67%->69.78%, vietocr_comparison_chart.png)
2. Kịch bản thuyết trình & Bộ 10 câu hỏi phản biện Hội đồng: Kich_Ban_Bao_Ve_TLCN_Hoi_Dong.docx
"""

import os
import sys
import shutil
import pandas as pd

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from docx import Document
from docx.shared import Inches as DocxInches, Pt as DocxPt, RGBColor as DocxRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACT_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
VIETOCR_DIR = os.path.join(BASE_DIR, "HCMUTE_VietOCR_Finetuned_Artifacts")
DEMO_DIR = os.path.join(BASE_DIR, "HCMUTE_DocAI_Demo_Package")

OUT_PPTX = os.path.join(BASE_DIR, "Slide_Bao_Ve_TLCN_Hoi_Dong.pptx")
OUT_DOCX = os.path.join(BASE_DIR, "Kich_Ban_Bao_Ve_TLCN_Hoi_Dong.docx")

CHART_CURVES = os.path.join(ARTIFACT_DIR, "training_results_curves.png")
CHART_DA = os.path.join(ARTIFACT_DIR, "domain_adaptation_comparison_chart.png")
CHART_VIETOCR = os.path.join(VIETOCR_DIR, "vietocr_comparison_chart.png")
CHART_FIELDS = os.path.join(ARTIFACT_DIR, "week7_field_accuracy_3tiers.png")
CHART_TIERS = os.path.join(ARTIFACT_DIR, "week7_verdict_3tiers_overview.png")
CHART_HITL = os.path.join(ARTIFACT_DIR, "week8_hitl_90trials_analysis.png")


def build_defense_pptx(output_path=OUT_PPTX):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total_slides = 17

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    BLUE = RGBColor(0x2E, 0x75, 0xB6)
    LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFB)
    CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
    ACCENT_AMBER = RGBColor(0xD9, 0x77, 0x06)
    ACCENT_GREEN = RGBColor(0x15, 0x80, 0x3D)
    TEXT_DARK = RGBColor(0x1F, 0x29, 0x37)
    TEXT_MUTED = RGBColor(0x4B, 0x55, 0x63)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    BORDER = RGBColor(0xD1, 0xD5, 0xDB)

    def _set_bg(slide, color):
        bg = slide.background
        bg.fill.solid()
        bg.fill.fore_color.rgb = color

    def _add_header(slide, title_text, subtitle_text, page_num):
        _set_bg(slide, LIGHT_BG)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.1), Inches(0.48))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = Pt(23)
        p.font.bold = True
        p.font.color.rgb = WHITE

        tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.62), Inches(12.1), Inches(0.32))
        p2 = tb2.text_frame.paragraphs[0]
        p2.text = subtitle_text
        p2.font.name = "Calibri"
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(10.5), Inches(0.28))
        pf = ft.text_frame.paragraphs[0]
        pf.text = "Bảo vệ Tiểu luận chuyên ngành AI — HCMUTE DocAI | GVHD: TS. Bùi Mạnh Quân"
        pf.font.name = "Calibri"
        pf.font.size = Pt(9.5)
        pf.font.color.rgb = TEXT_MUTED

        pg = slide.shapes.add_textbox(Inches(11.95), Inches(7.12), Inches(0.85), Inches(0.28))
        pp = pg.text_frame.paragraphs[0]
        pp.text = f"{page_num} / {total_slides}"
        pp.alignment = PP_ALIGN.RIGHT
        pp.font.name = "Calibri"
        pp.font.size = Pt(9.5)
        pp.font.bold = True
        pp.font.color.rgb = NAVY

    def _add_card(slide, left, top, width, height, title, bullets, accent=BLUE, title_size=14, body_size=11.6):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = BORDER
        card.line.width = Pt(1.0)

        top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = accent
        top_bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.16), Inches(width - 0.36), Inches(height - 0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.name = "Calibri"
        p0.font.size = Pt(title_size)
        p0.font.bold = True
        p0.font.color.rgb = NAVY
        p0.space_after = Pt(6)

        for b in bullets:
            p = tf.add_paragraph()
            p.text = f"• {b}"
            p.font.name = "Calibri"
            p.font.size = Pt(body_size)
            p.font.color.rgb = TEXT_DARK
            p.space_after = Pt(4.2)
        return card

    def _set_notes(slide, text):
        slide.notes_slide.notes_text_frame.text = text

    # ==================== SLIDE 1: TRANG BÌA ====================
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, NAVY)
    stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.62), Inches(13.333), Inches(0.88))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = BLUE
    stripe.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(0.65), Inches(11.6), Inches(0.95))
    p = tb.text_frame.paragraphs[0]
    p.text = "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP. HỒ CHÍ MINH (HCMUTE)\nKhoa Công nghệ Thông tin — Bảo vệ Tiểu luận chuyên ngành Trí tuệ Nhân tạo"
    p.font.name = "Calibri"
    p.font.size = Pt(14.5)
    p.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    tb_t = s1.shapes.add_textbox(Inches(0.85), Inches(1.85), Inches(11.6), Inches(2.25))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu"
    pt.font.name = "Calibri"
    pt.font.size = Pt(30)
    pt.font.bold = True
    pt.font.color.rgb = WHITE

    pt2 = tf_t.add_paragraph()
    pt2.text = "HCMUTE DocAI: Kết hợp YOLOv11n Domain Adaptation, VietOCR Fine-tuned, Rule Engine tất định và Human-in-the-Loop"
    pt2.font.name = "Calibri"
    pt2.font.size = Pt(17)
    pt2.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    pt2.space_before = Pt(10)

    tb_i = s1.shapes.add_textbox(Inches(0.85), Inches(4.55), Inches(11.6), Inches(1.75))
    tf_i = tb_i.text_frame
    tf_i.word_wrap = True
    for line in [
        "Giảng viên hướng dẫn: TS. Bùi Mạnh Quân",
        "Sinh viên thực hiện: Nguyễn Bách Tùng (23110166)  •  Nguyễn Hưng Nguyên (23110035)  •  Trần Cẩm Long (23110122)",
        "Học kỳ I, năm học 2026–2027",
    ]:
        pi = tf_i.add_paragraph()
        pi.text = line
        pi.font.name = "Calibri"
        pi.font.size = Pt(14.5)
        pi.font.color.rgb = WHITE
        pi.space_after = Pt(6)

    tb_b = s1.shapes.add_textbox(Inches(0.85), Inches(6.82), Inches(11.6), Inches(0.5))
    pb = tb_b.text_frame.paragraphs[0]
    pb.text = "10 nhóm biểu mẫu (T01–T10)  |  YOLOv11n Domain Adaptation  |  VietOCR VGG-Transformer  |  Rule Engine (FAR 0.00%)  |  Streamlit HITL"
    pb.font.name = "Calibri"
    pb.font.size = Pt(12.5)
    pb.font.bold = True
    pb.font.color.rgb = WHITE
    _set_notes(s1, "[Nguyễn Bách Tùng — ~30 giây]\nKính chào Quý Thầy/Cô trong Hội đồng. Giới thiệu nhóm 3 sinh viên và tên đề tài HCMUTE DocAI.")

    # ==================== SLIDE 2: ĐẶT VẤN ĐỀ & ĐỘNG LỰC ====================
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "1. Đặt vấn đề và động lực thực tiễn", "Nút thắt trong quy trình tiếp nhận, nhập liệu và thẩm định hồ sơ học vụ thủ công", 2)

    _add_card(
        s2, 0.55, 1.35, 5.95, 5.45,
        "Thực trạng xử lý hồ sơ tại Phòng Đào tạo",
        [
            "Mỗi học kỳ tiếp nhận lượng lớn đơn học vụ thuộc 9 nhóm biểu mẫu (T01–T09: xin điểm I, học 2 CTĐT, chuyển hệ, chuyển điểm, bảo lưu, bản sao sổ gốc, chuyển điểm ngoại ngữ, thay thế môn, miễn thi) và bảng điểm sinh viên (T10).",
            "Chuyên viên phải đọc từng trường thông tin (MSSV, họ tên, SĐT, mã môn, điểm, tín chỉ), đối chiếu quy chế (thang 10 ↔ thang 4 ↔ điểm chữ, danh mục CTĐT) và kiểm tra chữ ký, mộc đỏ hoàn toàn thủ công.",
            "Rủi ro sai sót cao vào mùa cao điểm; đặc biệt cần kiểm tra nhất quán tên trường lịch sử theo mốc chuyển đổi 01/01/2026 (ĐH Sư phạm Kỹ thuật TP.HCM → ĐH Công nghệ Kỹ thuật TP.HCM).",
        ],
        accent=NAVY,
    )
    _add_card(
        s2, 6.80, 1.35, 5.95, 5.45,
        "Thách thức kỹ thuật của bài toán DocAI tiếng Việt",
        [
            "Đa dạng bố cục: từ đơn hành chính 1 trang nhiều bảng nhỏ đến bảng điểm cổng thông tin kéo dài nhiều học kỳ, nhiều trang.",
            "Chênh lệch miền dữ liệu (Domain Gap): mô hình huấn luyện trên bản số sạch suy giảm mạnh khi gặp ảnh quét/ảnh chụp bị nghiêng, bóng đổ, cong giấy.",
            "Yêu cầu an toàn pháp lý học vụ: tuyệt đối hạn chế chấp thuận sai hồ sơ vi phạm (False Acceptance), cần kết hợp mô hình học sâu với Rule Engine tất định và hậu kiểm Human-in-the-Loop (HITL).",
        ],
        accent=BLUE,
    )
    _set_notes(s2, "[Nguyễn Bách Tùng — ~45 giây]\nNêu bài toán thực tế tại HCMUTE (10 biểu mẫu T01–T10, mốc đổi tên trường 01/01/2026) và 3 thách thức kỹ thuật cốt lõi.")

    # ==================== SLIDE 3: MỤC TIÊU & CÂU HỎI NGHIÊN CỨU ====================
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "2. Mục tiêu đề tài và các câu hỏi nghiên cứu", "Xây dựng quy trình học sâu đầu-cuối minh bạch, an toàn pháp lý và đo kiểm định lượng", 3)

    _add_card(
        s3, 0.55, 1.35, 5.95, 5.45,
        "Mục tiêu & phạm vi sản phẩm",
        [
            "Bao phủ đầy đủ 10 nhóm biểu mẫu học vụ HCMUTE (T01–T10).",
            "Huấn luyện & tinh chỉnh 2 mô hình học sâu cốt lõi: YOLOv11n (phát hiện bố cục + thích nghi miền) và VietOCR VGG-Transformer (nhận dạng tiếng Việt chuyên miền).",
            "Tích hợp tiền xử lý kiểu CamScanner, căn cột bảng điểm OpenCV, Rule Engine tất định và giao diện hậu kiểm HITL (Streamlit).",
            "Đóng gói 1-click (run_app.bat) kèm ONNX Runtime chạy được trên cả máy văn phòng không GPU.",
        ],
        accent=NAVY,
    )
    _add_card(
        s3, 6.80, 1.35, 5.95, 5.45,
        "5 câu hỏi nghiên cứu cốt lõi (RQ1–RQ5)",
        [
            "RQ1 (Fine-tuning VietOCR): Tinh chỉnh VGG-Transformer trên miền văn bản học vụ HCMUTE cải thiện Exact Match và CER bao nhiêu so với bản gốc?",
            "RQ2 (Domain Adaptation YOLOv11n): Tinh chỉnh thích nghi miền tăng mAP@0.5 và Recall như thế nào so với Zero-shot?",
            "RQ3 (Kiểm thử mù 3 tầng): Hệ thống tổng quát hóa ra sao trên tài liệu số, bản mô phỏng quét nhẹ và ảnh chụp tay thực địa?",
            "RQ4 (An toàn quy chế & HITL): Rule Engine kiểm soát FAR = 0.00% trên 60 ca biên như thế nào và HITL xử lý lỗi lan truyền ra sao?",
            "RQ5 (Tối ưu hóa triển khai): ONNX Runtime tăng tốc suy luận YOLOv11n trên CPU/GPU thế nào?",
        ],
        accent=BLUE,
    )
    _set_notes(s3, "[Nguyễn Bách Tùng — ~45 giây]\nGiới thiệu phạm vi 10 biểu mẫu, 2 mô hình học sâu cốt lõi và 5 câu hỏi nghiên cứu RQ1–RQ5.")

    # ==================== SLIDE 4: KIẾN TRÚC TỔNG THỂ HỆ THỐNG ====================
    s4 = prs.slides.add_slide(blank)
    _add_header(s4, "3. Kiến trúc tổng thể hệ thống HCMUTE DocAI", "Pipeline 5 tầng tách bạch: Tiền xử lý → YOLOv11n → VietOCR & cv2 → Rule Engine → HITL", 4)

    stages = [
        ("Tầng 1\nTiền xử lý", "document_scanner.py\n• Xoay EXIF\n• Cắt 4 góc giấy\n• Nắn phẳng phối cảnh\n• Tẩy bóng Magic Color", NAVY),
        ("Tầng 2\nBố cục & xác thực", "YOLOv11n (PT / ONNX)\n• Định vị vùng trường\n• Phân loại T01–T10\n• Dấu hiệu chữ ký\n• Mộc đỏ HSV + hình học", BLUE),
        ("Tầng 3\nOCR & bảng điểm", "VietOCR Fine-tuned\n• VGG19-BN + Transformer\n• Căn cột bảng điểm\n  bằng đường kẻ dọc cv2\n• Chuẩn hóa mã/điểm", RGBColor(0x0F, 0x76, 0x6E)),
        ("Tầng 4\nRule Engine", "rule_engine.py\n• Kiểm tra MSSV, SĐT\n• Quy đổi điểm 10↔4↔chữ\n• Kiểm tra CTĐT & tên trường\n• Cờ chuyển HITL an toàn", ACCENT_AMBER),
        ("Tầng 5\nWeb & HITL", "Streamlit (app.py)\n• Hiển thị trực quan\n• Sửa ô sai nhanh\n• Tái thẩm định tức thì\n• Xuất báo cáo CSV/JSON", ACCENT_GREEN),
    ]
    x_pos = 0.45
    for idx, (st_title, st_body, st_col) in enumerate(stages):
        box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x_pos), Inches(1.55), Inches(2.28), Inches(3.85))
        box.fill.solid()
        box.fill.fore_color.rgb = CARD_BG
        box.line.color.rgb = st_col
        box.line.width = Pt(1.8)

        hdr = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x_pos), Inches(1.55), Inches(2.28), Inches(0.75))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = st_col
        hdr.line.fill.background()
        th = hdr.text_frame
        th.word_wrap = True
        ph = th.paragraphs[0]
        ph.text = st_title
        ph.alignment = PP_ALIGN.CENTER
        ph.font.name = "Calibri"
        ph.font.size = Pt(13)
        ph.font.bold = True
        ph.font.color.rgb = WHITE

        tb = s4.shapes.add_textbox(Inches(x_pos + 0.12), Inches(2.40), Inches(2.04), Inches(2.85))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = st_body
        p.font.name = "Calibri"
        p.font.size = Pt(11.2)
        p.font.color.rgb = TEXT_DARK

        if idx < 4:
            arr = s4.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x_pos + 2.31), Inches(3.25), Inches(0.24), Inches(0.32))
            arr.fill.solid()
            arr.fill.fore_color.rgb = NAVY
            arr.line.fill.background()
        x_pos += 2.58

    note_box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(5.72), Inches(12.43), Inches(1.10))
    note_box.fill.solid()
    note_box.fill.fore_color.rgb = RGBColor(0xE8, 0xF0, 0xFE)
    note_box.line.color.rgb = BLUE
    tn = s4.shapes.add_textbox(Inches(0.65), Inches(5.86), Inches(12.0), Inches(0.85))
    tfn = tn.text_frame
    tfn.word_wrap = True
    pn = tfn.paragraphs[0]
    pn.text = "Điểm mạnh kiến trúc: Tách bạch hoàn toàn tầng Nhận thức xác suất (AI: YOLOv11n + VietOCR) khỏi tầng Phán quyết tất định (Rule Engine). Khi AI đọc thiếu hoặc độ tin cậy < 75%, hệ thống tự động gắn cờ chuyển kiểm tra thủ công (HITL) thay vì tự kết luận sai."
    pn.font.name = "Calibri"
    pn.font.size = Pt(12.2)
    pn.font.bold = True
    pn.font.color.rgb = NAVY
    _set_notes(s4, "[Nguyễn Bách Tùng — ~1 phút]\nGiải thích luồng 5 tầng và triết lý tách tầng nhận thức AI xác suất khỏi tầng phán quyết tất định.")

    # ==================== SLIDE 5: DỮ LIỆU & CHỐNG RÒ RỈ DỮ LIỆU ====================
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "4. Bộ dữ liệu và chiến lược kiểm soát rò rỉ dữ liệu", "Tuân thủ Document-level Split và phân tách minh bạch 3 tầng đánh giá cuối", 5)

    _add_card(
        s5, 0.55, 1.35, 5.95, 5.45,
        "Dữ liệu huấn luyện & tinh chỉnh thích nghi miền",
        [
            "Xây dựng bộ sinh hồ sơ tự động cho 9 loại đơn DOCX (T01–T09) và HTML bảng điểm cổng đào tạo (T10) với mốc tên trường nhất quán trước/sau 01/01/2026.",
            "Huấn luyện nền YOLOv11n trên tài liệu chuẩn + tinh chỉnh Domain Adaptation trên ảnh chụp thực tế (Document-level Split, 0 trùng mã băm SHA-256 ở tầng YOLO).",
            "Xây dựng tập cắt dòng chữ tiếng Việt chuyên miền HCMUTE (họ tên, MSSV, tên môn, điểm số) để tinh chỉnh VietOCR (đánh giá độc lập trên 867 mẫu test).",
        ],
        accent=NAVY,
    )
    _add_card(
        s5, 6.80, 1.35, 5.95, 5.45,
        "Phân tách 3 tầng đánh giá cuối độc lập (Zero Leakage)",
        [
            "Tầng 1 — Kiểm thử mù tài liệu số (frozen_clean, N = 30 hồ sơ mới BTEST_001–030, seed 20261123): loại trừ 100% 140 MSSV, 128 họ tên, 117 SĐT tập cũ & thực địa; đóng băng code và chạy đúng 1 lần duy nhất.",
            "Tầng 2 — Kiểm thử mù mô phỏng quét nhẹ (frozen_simscan, N = 30): xoay ±1.2°, mờ nhẹ, nhiễu hạt giấy, nén JPEG Q82; chạy đúng 1 lần duy nhất.",
            "Tầng 3 — Stress-test ảnh chụp camera cầm tay (real_scanned, N = 30 tờ giấy thật FTEST_001–030): tách riêng làm tập khảo sát lỗi & khoảng cách miền, không trộn vào tập mù.",
        ],
        accent=BLUE,
    )
    _set_notes(s5, "[Nguyễn Bách Tùng — ~1 phút]\nTrình bày nguồn dữ liệu huấn luyện YOLO/VietOCR và kỷ luật chống rò rỉ dữ liệu 3 tầng.")

    # ==================== SLIDE 6: TIỀN XỬ LÝ SCAN & CĂN CỘT BẢNG ĐIỂM ====================
    s6 = prs.slides.add_slide(blank)
    _add_header(s6, "5. Tiền xử lý tài liệu kiểu CamScanner và căn cột bảng điểm (cv2)", "Thị giác máy tính cổ điển bổ trợ cho mạng học sâu trước biến dạng phối cảnh và lệch cột", 6)

    _add_card(
        s6, 0.55, 1.35, 5.95, 5.45,
        "Auto Document Scanner & xác thực dấu hiệu chữ ký/mộc",
        [
            "Tự động xoay EXIF, dò biên 4 góc giấy lớn nhất và nắn phẳng phối cảnh 4 điểm (perspective transform).",
            "Tẩy bóng đổ nền cục bộ kết hợp cân bằng tương phản Magic Color, giữ sắc nét chữ in đồng thời bảo toàn kênh màu đỏ con dấu và mực xanh chữ ký.",
            "Định danh chuẩn xác: 'Phát hiện dấu hiệu nét mực chữ ký (Signature Presence)' và 'Dấu hiệu mộc đỏ (HSV + mộc tròn hình học)' — đạt 27/27 (100%) mộc đỏ trên cả 3 tầng.",
        ],
        accent=BLUE,
    )
    _add_card(
        s6, 6.80, 1.35, 5.95, 5.45,
        "Căn cột bảng điểm bằng đường kẻ dọc OpenCV (_detect_transcript_vertical_gridlines)",
        [
            "Bản in A4 có cột Tên môn học hẹp và xuống nhiều dòng khiến tỷ lệ cột cố định bị lệch phải 1 cột (Tín chỉ đọc nhầm sang Điểm 10).",
            "Giải pháp: lọc biên dọc Sobel X + giãn ngang (3,1) + mở hình thái dọc MORPH_OPEN trong trang đầu để định vị chính xác 11 vạch chia 10 cột thực tế.",
            "Kết quả trên 3 bảng điểm giấy quét từng trang (FTEST_028–030): hết lệch cột tín chỉ; khớp mã môn 20/24, 29/30, 34/35; khớp điểm số 19/20 (95.0%), 25/26 (96.2%), 28/33 (84.8%); 0% suy giảm trên ảnh cổng đào tạo.",
        ],
        accent=NAVY,
    )
    _set_notes(s6, "[Nguyễn Bách Tùng — ~1 phút]\nGiải thích phần tiền xử lý OpenCV bổ trợ trực tiếp cho 2 mô hình học sâu phía sau. Chuyển lời sang Nguyễn Hưng Nguyên trình bày chi tiết quá trình huấn luyện Học sâu và thực nghiệm.")

    # ==================== SLIDE 7 (MỚI): HUẤN LUYỆN HỌC SÂU 1/2 — YOLOv11n ====================
    s7 = prs.slides.add_slide(blank)
    _add_header(s7, "6. Huấn luyện học sâu (1/2): YOLOv11n Layout Detection & Domain Adaptation", "Chiến lược huấn luyện 2 giai đoạn trên Kaggle GPU T4 (Base imgsz=1024 → Domain Adaptation imgsz=1280)", 7)

    if os.path.exists(CHART_CURVES):
        s7.shapes.add_picture(CHART_CURVES, Inches(0.45), Inches(1.28), width=Inches(7.65))

    _add_card(
        s7, 8.28, 1.28, 4.52, 5.55,
        "Cấu hình huấn luyện YOLOv11n (2 giai đoạn)",
        [
            "Giai đoạn 1 — Huấn luyện nền (train_yolov11_vietocr_kaggle.ipynb): yolo11n.pt (đối chứng với yolov8n), 50 epochs, imgsz = 1024, batch = 16, AdamW (lr0 = 0.001), patience = 12.",
            "Giai đoạn 2 — Thích nghi miền thực tế (train_yolov11_domain_adaptation_kaggle.ipynb): nâng độ phân giải lên imgsz = 1280 để giữ nét các ô chữ nhỏ (điểm, tín chỉ, mã môn).",
            "Siêu tham số Domain Adaptation: 50 epochs, patience = 15, batch = 8 (GPU T4 16GB), AdamW (lr0 = 0.0008, lrf = 0.01, weight_decay = 0.0005).",
            "Data Augmentation cho văn bản: xoay nhẹ degrees = 4.0°, giảm mosaic = 0.3 để không phá vỡ cấu trúc bảng biểu.",
            "Đường cong loss (box/cls/dfl) hội tụ ổn định, không quá khớp.",
        ],
        accent=NAVY,
        title_size=13.5,
        body_size=11.0,
    )
    _set_notes(
        s7,
        "[Nguyễn Hưng Nguyên — ~1 phút 15 giây]\n"
        "- Trình bày chi tiết quá trình huấn luyện học sâu cho mô hình phát hiện bố cục YOLOv11n trên Kaggle GPU T4.\n"
        "- Nhấn mạnh chiến lược 2 giai đoạn: (1) huấn luyện nền ở imgsz=1024, AdamW lr0=0.001, (2) tinh chỉnh thích nghi miền (Domain Adaptation) trên ảnh chụp thực tế ở imgsz=1280, giảm lr0 xuống 0.0008, giảm mosaic=0.3 và giới hạn góc xoay 4 độ để giữ cấu trúc hàng/cột văn bản.\n"
        "- Chỉ vào biểu đồ training_results_curves.png cho thấy các hàm mất mát box_loss, cls_loss, dfl_loss giảm đều và mAP hội tụ tốt.",
    )

    # ==================== SLIDE 8: KẾT QUẢ YOLOv11n DOMAIN ADAPTATION (RQ2) ====================
    s8 = prs.slides.add_slide(blank)
    _add_header(s8, "7. Kết quả nhận dạng bố cục: YOLOv11n Domain Adaptation (RQ2)", "Tinh chỉnh thích nghi miền tăng mạnh mAP@0.5 (+24.19%) và Recall (+19.22%) so với Zero-shot", 8)

    if os.path.exists(CHART_DA):
        s8.shapes.add_picture(CHART_DA, Inches(0.45), Inches(1.30), width=Inches(7.75))

    _add_card(
        s8, 8.40, 1.30, 4.40, 5.50,
        "So sánh Baseline vs Domain-Adapted",
        [
            "Precision: 29.19% → 40.48% (+11.29%).",
            "Recall: 14.89% → 34.11% (+19.22%).",
            "mAP@0.5: 10.53% → 34.72% (+24.19%).",
            "mAP@0.5:0.95: 2.66% → 12.22% (+9.56%).",
            "Các lớp định danh cốt lõi đạt khá cao: faculty (65.9%), dob (63.8%), major (63.7%), student_name (59.4%), student_id (48.2%).",
            "Các ô bảng rất nhỏ (course_code, credits) được kết hợp thêm bộ căn lưới OpenCV để bù đắp hoàn hảo cho hộp biên YOLO.",
        ],
        accent=NAVY,
        title_size=13.5,
        body_size=11.4,
    )
    _set_notes(s8, "[Nguyễn Hưng Nguyên — ~1 phút]\nTrả lời RQ2: phân tích bước nhảy +24.19% mAP@0.5 sau Domain Adaptation và giải thích vì sao các ô bảng rất nhỏ cần kết hợp thêm bộ tách lưới hình học.")

    # ==================== SLIDE 9 (MỚI): HUẤN LUYỆN HỌC SÂU 2/2 — VIETOCR (RQ1) ====================
    s9 = prs.slides.add_slide(blank)
    _add_header(s9, "8. Huấn luyện học sâu (2/2): Fine-tuning VietOCR VGG-Transformer (RQ1)", "Tinh chỉnh chuyên miền học vụ HCMUTE tăng Exact Match từ 51.67% lên 69.78% (+18.11%)", 9)

    if os.path.exists(CHART_VIETOCR):
        s9.shapes.add_picture(CHART_VIETOCR, Inches(0.45), Inches(1.28), width=Inches(7.65))

    _add_card(
        s9, 8.28, 1.28, 4.52, 5.55,
        "Kiến trúc, siêu tham số & kết quả RQ1 (867 mẫu test)",
        [
            "Kiến trúc học sâu: CNN Backbone VGG19-BN (trích đặc trưng ảnh dòng chữ) + Transformer Encoder-Decoder (Multi-Head Attention sinh chuỗi tiếng Việt có dấu).",
            "Cấu hình fine-tuning (train_vietocr_finetune_kaggle.ipynb): 12.000 iterations (~28 epochs), batch_size = 32, OneCycleLR (max_lr = 1e-4, pct_start = 0.1).",
            "Hội tụ (train_vietocr.log): train loss giảm từ 1.274 → 0.500; checkpoint tốt nhất đạt valid loss = 0.630 (acc full seq = 85.53%, acc per char = 87.34%).",
            "Kết quả RQ1 trên 867 mẫu kiểm thử độc lập:",
            "  • Exact Match: 51.67% → 69.78% (+18.11%, từ 448 lên 605/867 mẫu đúng tuyệt đối).",
            "  • CER (tỷ lệ lỗi ký tự): 50.62% → 42.98% (-7.64%).",
        ],
        accent=BLUE,
        title_size=13.3,
        body_size=11.0,
    )
    _set_notes(
        s9,
        "[Nguyễn Hưng Nguyên — ~1 phút 15 giây]\n"
        "- Trả lời trực tiếp RQ1 về mô hình học sâu thứ hai: VietOCR kiến trúc VGG19-BN kết hợp Transformer.\n"
        "- Nêu rõ quá trình fine-tuning 12.000 iterations (~28 epochs) với OneCycleLR max_lr = 1e-4 trên Kaggle GPU, train loss giảm từ 1.274 xuống 0.500.\n"
        "- Kết quả trên 867 mẫu test cho thấy Exact Match tăng vọt +18.11% (từ 448 lên 605 mẫu đúng tuyệt đối) và tỷ lệ lỗi ký tự CER giảm 7.64% so với bản pre-trained gốc.",
    )

    # ==================== SLIDE 10: KẾT QUẢ KIỂM THỬ MÙ 3 TẦNG (RQ3) ====================
    s10 = prs.slides.add_slide(blank)
    _add_header(s10, "9. Kết quả kiểm thử mù đầu-cuối 3 tầng (RQ3)", "Ổn định cao giữa tài liệu số (75.14%) và mô phỏng nhiễu quét (73.86%), chữ ký & mộc đỏ 100%", 10)

    if os.path.exists(CHART_FIELDS):
        s10.shapes.add_picture(CHART_FIELDS, Inches(0.45), Inches(1.28), width=Inches(8.55))

    _add_card(
        s10, 9.15, 1.28, 3.65, 5.55,
        "Tổng hợp 2 tầng mù (N = 30/tầng)",
        [
            "Tầng 1 — frozen_clean: Thẩm định trước HITL 20/30 (66.67%), cấp trường 529/704 (75.14%).",
            "Tầng 2 — frozen_simscan: Thẩm định trước HITL 18/30 (60.00%), cấp trường 520/704 (73.86%).",
            "Suy giảm dưới nhiễu quét nhẹ chỉ -1.28% ở cấp trường.",
            "Chữ ký & mộc đỏ: 27/27 (100%) trên cả 2 tầng.",
            "MSSV: 83.33% (clean) và 90.00% (simscan); SĐT: 85.19%; Tín chỉ: 71.64%–73.13%.",
        ],
        accent=NAVY,
        title_size=13.5,
        body_size=11.4,
    )
    _set_notes(s10, "[Nguyễn Hưng Nguyên — ~1 phút]\nPhân tích kết quả kiểm thử mù 1 lần chạy duy nhất trên bộ mới BTEST_001–030 (Tầng 1 và Tầng 2).")

    # ==================== SLIDE 11: KHOẢNG CÁCH MIỀN & QUY CHUẨN ĐẦU VÀO ====================
    s11 = prs.slides.add_slide(blank)
    _add_header(s11, "10. Phân tích khoảng cách miền thực địa và quy chuẩn đầu vào", "Đối chứng 3 tầng làm cơ sở thiết kế quy trình tiếp nhận hồ sơ khả thi tại Phòng Đào tạo", 11)

    if os.path.exists(CHART_TIERS):
        s11.shapes.add_picture(CHART_TIERS, Inches(0.55), Inches(1.35), width=Inches(6.35))

    _add_card(
        s11, 7.15, 1.35, 5.65, 2.55,
        "Stress-test trên 30 ảnh chụp camera cầm tay (Tầng 3)",
        [
            "Thẩm định trước HITL tăng từ 2/30 (camera thô) lên 8/30 (26.67%) khi bật scanner nội bộ; FAR vẫn giữ 0/2 (0.00%).",
            "Chính xác cấp trường 376/721 (52.15%): Mộc đỏ 27/27 (100%), Họ tên 25/30 (83.33%), MSSV 22/30 (73.33%).",
            "Bóng đổ, cong giấy và ghép dọc đa trang là nguyên nhân chính gây suy giảm so với Tầng 1 & Tầng 2.",
        ],
        accent=ACCENT_AMBER,
        title_size=13.5,
        body_size=11.4,
    )
    _add_card(
        s11, 7.15, 4.15, 5.65, 2.65,
        "Phạm vi triển khai chuẩn khuyến nghị",
        [
            "Đơn học vụ giấy (T01–T09): quét bằng máy scan văn phòng hoặc app CamScanner / Adobe Scan trước khi tải lên.",
            "Bảng điểm học tập (T10): nộp trực tiếp file PDF hoặc ảnh xuất từ cổng thông tin sinh viên.",
            "Kết hợp giao diện hậu kiểm HITL để chuyên viên rà soát nhanh các cảnh báo và chốt phán quyết an toàn 100%.",
        ],
        accent=ACCENT_GREEN,
        title_size=13.5,
        body_size=11.4,
    )
    _set_notes(s11, "[Nguyễn Hưng Nguyên — ~45 giây]\nBáo cáo thẳng thắn khoảng cách miền Tầng 3 và chốt quy chuẩn đầu vào. Chuyển lời sang Trần Cẩm Long.")

    # ==================== SLIDE 12: RULE ENGINE 60 CA BIÊN & PHÂN TÍCH LỖI (RQ4 - 1/2) ====================
    s12 = prs.slides.add_slide(blank)
    _add_header(s12, "11. Kiểm soát an toàn quy chế (Rule Engine) và phân tích lỗi (RQ4 — 1/2)", "Bảo đảm FAR = 0.00% trên 60 ca biên độc lập và bóc tách minh bạch sai số lan truyền từ OCR", 12)

    _add_card(
        s12, 0.55, 1.35, 4.00, 5.45,
        "Rule Engine độc lập (60 ca biên)",
        [
            "Bộ unit test biên độc lập: test_rule_engine_boundary.py (5 nhóm luật R1x–R5x, >25 mã luật).",
            "Khớp chính xác kỳ vọng: 60 / 60 ca (100.00%).",
            "FAR = 0.00% (0 / 42 ca vi phạm bị lọt).",
            "FRR = 0.00% (0 / 18 ca chuẩn bị bác bỏ oan).",
            "Kích hoạt HITL: 42 / 60 ca (100% ca bất thường được chuyển kiểm tra thủ công).",
            "Chuẩn hóa tên trường lịch sử theo mốc 01/01/2026 và ngày hiệu lực phôi ISO 15/05/2020.",
        ],
        accent=ACCENT_GREEN,
        title_size=13.5,
        body_size=11.1,
    )
    _add_card(
        s12, 4.72, 1.35, 4.00, 5.45,
        "Phân tích ca FAR đầu-cuối (BTEST_011)",
        [
            "Trên Blind Test v2 (2 ca gài lỗi): BTEST_020 (MSSV 7 số) bị chặn đúng INVALID.",
            "Ca BTEST_011 (T04 gài SĐT 8 số '09165421') bị lọt VALID (FAR 1/2) do OCR bỏ trống SĐT nên luật R1A không kích hoạt.",
            "Nhóm giữ nguyên kết quả 1 lần chạy (không vá ngược tập mù) để bảo toàn tính khách quan khoa học.",
            "Khẳng định: cần kết hợp luật kiểm tra khuyết SĐT bắt buộc và hậu kiểm HITL.",
        ],
        accent=ACCENT_AMBER,
        title_size=13.5,
        body_size=11.1,
    )
    _add_card(
        s12, 8.88, 1.35, 3.90, 5.45,
        "Bóc tách lỗi gốc rễ trong 90 lượt HITL",
        [
            "Tập phát triển N=17: 85.7% lỗi do OCR, 14.3% do lệch ô bảng, 0.0% do Rule Engine.",
            "Phát hiện 3 nhóm cảnh báo bảo thủ thực tế ở 90 lượt HITL:",
            "• T03 (FTEST_009): OCR nhầm '@' → '0' làm rò chuỗi 'hcmute' vào school_name kích hoạt [R17]/[R1B].",
            "• T07 (FTEST_019): danh mục CTĐT mẫu chưa có ENGL430437 & ENGL530537 ([R41]).",
            "• T06_BAN_SAO_SO_GOC: phôi đơn giấy không in ô MSSV.",
        ],
        accent=NAVY,
        title_size=13.5,
        body_size=11.0,
    )
    _set_notes(s12, "[Trần Cẩm Long — ~1 phút]\nTrình bày Rule Engine độc lập 60/60 (FAR 0%), phân tích trung thực ca BTEST_011 và 3 nhóm lỗi gốc rễ phát hiện trong thực nghiệm HITL.")

    # ==================== SLIDE 13 (MỚI): THỰC NGHIỆM HITL 90 LƯỢT THẬT (RQ4 - 2/2) ====================
    s13_hitl = prs.slides.add_slide(blank)
    _add_header(s13_hitl, "12. Thực nghiệm bấm giờ HITL đối chứng chéo 90 lượt thật (RQ4 — 2/2)", "N = 3 người độc lập (45 MANUAL + 45 AI_HITL, 0 Memory Bias): giảm 66.11% công sức người & chặn 100% vi phạm", 13)

    if os.path.exists(CHART_HITL):
        s13_hitl.shapes.add_picture(CHART_HITL, Inches(0.42), Inches(1.42), width=Inches(8.15))

    _add_card(
        s13_hitl, 8.70, 1.28, 4.12, 5.55,
        "Kết quả thực chứng 90 lượt (hitl_raw_timing_logs.csv)",
        [
            "Công sức thao tác người (Review + Edit + Confirm): giảm 66.11% trung vị (105.50s → 35.75s) và 61.91% trung bình (102.92s → 39.20s), ổn định ở cả P01/P02/P03 (-59% đến -71%).",
            "Tổng thời gian đồng bộ: giảm 13.42% trung vị (105.71s → 91.52s) do chờ AI đồng bộ TB 58.5s (59.6%) → chạy nền bất đồng bộ sẽ xóa 58.5s chờ.",
            "Tự động hóa cấp trường: 98.21% (1.368/1.393 ô), chỉ sửa TB 0.56 ô/hồ sơ; Zero-edit đạt 68.89% (31/45, rà soát 32.23s).",
            "An toàn vượt trội: AI+HITL chặn 3/3 vi phạm (0% FAR trên FTEST_012 & FTEST_021), trong khi MANUAL bỏ sót lỗi MSSV 7 số trên FTEST_021 ở 2/2 lượt!",
        ],
        accent=ACCENT_GREEN,
        title_size=13.0,
        body_size=10.8,
    )
    _set_notes(
        s13_hitl,
        "[Trần Cẩm Long — ~1 phút 15 giây]\n"
        "- Trình bày bằng chứng định lượng mạnh nhất từ Tuần 8: 90 lượt đo thực tế trên công cụ bấm giờ tự động hitl_timer_app.py (N=3, 0 vi phạm Memory Bias).\n"
        "- Nhấn mạnh 2 phát hiện đắt giá: (1) công sức thao tác người giảm 66.11% trung vị (105.50s → 35.75s), 98.21% ô tự động (chỉ sửa 0.56 ô/hồ sơ); phần 58.5s chờ AI đồng bộ có thể triệt tiêu bằng hàng đợi chạy nền; (2) nhập tay MANUAL bỏ sót lỗi MSSV 7 chữ số trên FTEST_021 ở 2/2 lượt trong khi AI+HITL chặn đúng 100%.",
    )

    # ==================== SLIDE 14: TỐI ƯU HÓA ONNX & BENCHMARK PHẦN CỨNG (RQ5) ====================
    s13 = prs.slides.add_slide(blank)
    _add_header(s13, "13. Tối ưu hóa triển khai ONNX Runtime và benchmark phần cứng (RQ5)", "Tách bạch độ trễ riêng YOLOv11n với độ trễ toàn quy trình End-to-End và kiểm chứng độ trung thực 100%", 14)

    rows_b = [
        ["Độ phân giải", "Engine", "Phần cứng", "Latency TB (ms)", "FPS", "Kích thước", "Tăng tốc"],
        ["640 × 640", "PyTorch (.pt)", "GPU (RTX 3050 Ti)", "19.36 ms", "51.6", "5.27 MB", "1.00×"],
        ["640 × 640", "ONNX (.onnx)", "GPU (CUDA EP)", "10.67 ms", "93.7", "9.95 MB", "1.81×"],
        ["640 × 640", "PyTorch (.pt)", "CPU (Core i5-12500H)", "106.83 ms", "9.4", "5.27 MB", "1.00×"],
        ["640 × 640", "ONNX (.onnx)", "CPU (CPU EP)", "43.24 ms", "23.1", "9.95 MB", "2.47×"],
        ["1280 × 1280", "PyTorch (.pt)", "GPU (RTX 3050 Ti)", "20.43 ms", "49.0", "5.27 MB", "1.00×"],
        ["1280 × 1280", "PyTorch (.pt)", "CPU (Core i5-12500H)", "255.22 ms", "3.9", "5.27 MB", "1.00×"],
        ["1280 × 1280", "ONNX (.onnx)", "CPU (CPU EP)", "208.97 ms", "4.8", "9.95 MB", "1.22×"],
    ]
    tbl_shape = s13.shapes.add_table(len(rows_b), 7, Inches(0.55), Inches(1.35), Inches(12.23), Inches(3.55))
    tbl = tbl_shape.table
    for ci, cw in enumerate([1.45, 1.75, 2.65, 1.75, 1.05, 1.45, 2.13]):
        tbl.columns[ci].width = Inches(cw)
    for ri, rdata in enumerate(rows_b):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(11.5 if ri == 0 else 11)
            p.alignment = PP_ALIGN.CENTER
            if ri == 0:
                p.font.bold = True
                p.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
            else:
                p.font.color.rgb = TEXT_DARK
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xE8, 0xF0, 0xFE) if "ONNX" in rdata[1] else CARD_BG
                if "ONNX" in rdata[1] and ci == 6:
                    p.font.bold = True
                    p.font.color.rgb = ACCENT_GREEN

    _add_card(
        s13, 0.55, 5.12, 12.23, 1.75,
        "Kiểm chứng độ trung thực & độ trễ toàn quy trình (End-to-End, imgsz = 1280)",
        [
            "Độ trung thực PyTorch ↔ ONNX: khớp 98/98 hộp biên trên 4 mẫu đối chứng (100.0%, Mean IoU = 1.000, Max Conf Diff ≤ 3×10⁻⁶, 100% phán quyết giống hệt).",
            "Độ trễ toàn quy trình End-to-End: 8.06–15.67 giây trên GPU (RTX 3050 Ti) và 28.77–80.20 giây trên CPU (Core i5-12500H) do VietOCR chạy tuần tự nhiều dòng → tối ưu tiếp theo bằng batching VietOCR & hàng đợi chạy nền.",
        ],
        accent=BLUE,
        title_size=13.2,
        body_size=11.1,
    )
    _set_notes(s13, "[Trần Cẩm Long — ~45 giây]\nTrình bày benchmark ONNX vs PyTorch (50 lần lặp), độ trung thực 100% IoU=1.0 và tách rõ độ trễ riêng YOLO với độ trễ End-to-End CPU/GPU.")

    # ==================== SLIDE 15: DEMO SẢN PHẨM WEB APP & ĐÓNG GÓI ====================
    s14 = prs.slides.add_slide(blank)
    _add_header(s14, "14. Sản phẩm ứng dụng Web Streamlit (HCMUTE DocAI) và kịch bản Demo", "Giao diện trực quan cho chuyên viên đào tạo kèm công cụ bấm giờ HITL và gói 1-click", 15)

    _add_card(
        s14, 0.55, 1.35, 5.95, 5.45,
        "4 chức năng chính trên giao diện Web (app.py) & HITL Timer",
        [
            "Tab 1 — Thẩm định hồ sơ & bảng điểm: tải ảnh/PDF, chọn engine PyTorch hoặc ONNX, bật/tắt Auto Document Scanner, xem khung phát hiện và dấu hiệu chữ ký/mộc đỏ.",
            "Tab 2 — Hậu kiểm Human-in-the-Loop (HITL): chỉnh sửa trực tiếp các trường trích xuất và bảng môn học, tự động tái chạy Rule Engine ngay khi lưu.",
            "Tab 3 — Báo cáo thẩm định & bộ luật quy chế: hiển thị chi tiết từng luật R1x–R5x, lý do chuyển HITL và mốc tên trường lịch sử 01/01/2026.",
            "Tab 4 — Dashboard thực nghiệm & hitl_timer_app.py: trực quan hóa đầy đủ RQ1–RQ5, Blind Test v2, 60 ca biên và 90 lượt bấm giờ HITL thật.",
        ],
        accent=NAVY,
    )
    _add_card(
        s14, 6.80, 1.35, 5.95, 5.45,
        "Gói triển khai 1-click & kịch bản Live Demo trước Hội đồng",
        [
            "Đóng gói hoàn chỉnh tại HCMUTE_DocAI_Demo_Package.zip (run_app.bat + run_hitl_timer.bat + HUONG_DAN_CAI_DAT.md), tự động cài môi trường và chạy 100% cục bộ không cần mạng.",
            "Kịch bản Demo 1 (Đơn học vụ hợp lệ): tải mẫu đơn có chữ ký & mộc đỏ → hệ thống trích xuất đầy đủ thông tin và kết luận VALID.",
            "Kịch bản Demo 2 (Hồ sơ gài lỗi quy chế): tải BTEST_020 / FTEST_021 (sai MSSV 7 số) → hệ thống chặn INVALID và bật cờ chuyển HITL.",
            "Kịch bản Demo 3 (Bảng điểm T10 nhiều học kỳ): trình diễn căn cột tự động theo đường kẻ dọc cv2 và xuất báo cáo thẩm định.",
        ],
        accent=ACCENT_GREEN,
    )
    _set_notes(s14, "[Trần Cẩm Long — ~45 giây]\nGiới thiệu Web App 4 tab, gói 1-click run_app.bat và mở sẵn app.py chạy 3 kịch bản demo nếu Hội đồng yêu cầu.")

    # ==================== SLIDE 16: KẾT LUẬN, HẠN CHẾ & HƯỚNG PHÁT TRIỂN ====================
    s15 = prs.slides.add_slide(blank)
    _add_header(s15, "15. Kết luận, hạn chế hiện tại và hướng phát triển", "Đánh giá khách quan toàn bộ kết quả 8 tuần và lộ trình triển khai thực tế", 16)

    _add_card(
        s15, 0.55, 1.35, 3.95, 5.45,
        "Kết quả đạt được",
        [
            "Hoàn thiện hệ thống DocAI đầu-cuối cho 10 nhóm biểu mẫu HCMUTE (T01–T10) và đóng gói 1-click.",
            "Fine-tuning VietOCR tăng EM 51.67% → 69.78% (+18.11%), giảm CER -7.64%; YOLOv11n Domain Adaptation tăng mAP@0.5 10.53% → 34.72% (+24.19%).",
            "Kiểm thử mù 1 lần chạy đạt 75.14% (clean) & 73.86% (simscan); chữ ký/mộc 100%; Rule Engine 60/60 (FAR 0%).",
            "90 lượt HITL thật: giảm 66.11% công sức người, 98.21% ô tự động, chặn 3/3 vi phạm (MANUAL lọt 2/2 FTEST_021).",
        ],
        accent=ACCENT_GREEN,
        title_size=13.5,
        body_size=10.8,
    )
    _add_card(
        s15, 4.70, 1.35, 3.95, 5.45,
        "Hạn chế còn tồn tại",
        [
            "Ảnh chụp camera cầm tay bóng đổ, cong giấy và bảng điểm ghép đa trang vẫn có khoảng cách miền lớn (8/30 trước HITL).",
            "Chờ suy luận AI đồng bộ còn cao (TB 58.5s/hồ sơ trong phiên HITL do VietOCR tuần tự nhiều dòng).",
            "Các ca lỗi biên đã định vị: BTEST_011 (khuyết SĐT), T03 email lỗi '@' rò chữ 'hcmute' sang [R1B], danh mục CTĐT mẫu thiếu ENGL430437/530537 ([R41]).",
        ],
        accent=ACCENT_AMBER,
        title_size=13.5,
        body_size=10.8,
    )
    _add_card(
        s15, 8.85, 1.35, 3.93, 5.45,
        "Hướng phát triển",
        [
            "Chuyển suy luận AI sang hàng đợi bất đồng bộ (Async Queue) + gom lô VietOCR ONNX để xóa 58.5s chờ đồng bộ và đạt >60% năng suất thực.",
            "Vá 3 lỗi nghiệp vụ đã bóc tách (R1A khuyết SĐT, cô lập R1B khỏi email, bổ sung ENGL430437/530537) và đối chứng thêm bản quét app CamScanner.",
            "Khảo sát VLM cục bộ (LayoutLMv3/Donut), xác thực sinh trắc học chữ ký và tích hợp REST API với CSDL Đào tạo HCMUTE.",
        ],
        accent=BLUE,
        title_size=13.5,
        body_size=10.8,
    )
    _set_notes(s15, "[Trần Cẩm Long — ~1 phút]\nTóm tắt toàn bộ thành quả 8 tuần (gồm 2 mô hình học sâu, Blind Test v2, 60 ca biên và 90 lượt HITL thật), thừa nhận thẳng thắn hạn chế và nêu hướng phát triển cụ thể.")

    # ==================== SLIDE 17: CẢM ƠN & HỎI ĐÁP ====================
    s16 = prs.slides.add_slide(blank)
    _set_bg(s16, NAVY)
    tb16 = s16.shapes.add_textbox(Inches(1.0), Inches(2.25), Inches(11.3), Inches(2.4))
    tf16 = tb16.text_frame
    tf16.word_wrap = True
    p16 = tf16.paragraphs[0]
    p16.text = "Trân trọng cảm ơn Quý Thầy/Cô trong Hội đồng!"
    p16.alignment = PP_ALIGN.CENTER
    p16.font.name = "Calibri"
    p16.font.size = Pt(36)
    p16.font.bold = True
    p16.font.color.rgb = WHITE

    p16b = tf16.add_paragraph()
    p16b.text = "Nhóm kính mong nhận được những ý kiến nhận xét và câu hỏi phản biện từ Quý Hội đồng."
    p16b.alignment = PP_ALIGN.CENTER
    p16b.font.name = "Calibri"
    p16b.font.size = Pt(18)
    p16b.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    p16b.space_before = Pt(14)

    p16c = tf16.add_paragraph()
    p16c.text = "GVHD: TS. Bùi Mạnh Quân\nNguyễn Bách Tùng (23110166)  •  Nguyễn Hưng Nguyên (23110035)  •  Trần Cẩm Long (23110122)"
    p16c.alignment = PP_ALIGN.CENTER
    p16c.font.name = "Calibri"
    p16c.font.size = Pt(14.5)
    p16c.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    p16c.space_before = Pt(28)
    _set_notes(s16, "[Cả nhóm]\nCảm ơn Hội đồng, sẵn sàng trả lời 12 câu hỏi phản biện trong Kich_Ban_Bao_Ve_TLCN_Hoi_Dong.docx và Live Demo app.py.")

    prs.save(output_path)
    print(f"✅ Đã xuất Slide bảo vệ Hội đồng (17 slide) tại: {output_path}")


def build_defense_docx(output_path=OUT_DOCX):
    df_clean = pd.read_csv(os.path.join(ARTIFACT_DIR, "final_blind_test_frozen_clean_field_accuracy.csv"))
    df_sim = pd.read_csv(os.path.join(ARTIFACT_DIR, "final_blind_test_frozen_simscan_field_accuracy.csv"))
    df_real = pd.read_csv(os.path.join(ARTIFACT_DIR, "final_blind_test_real_scanned_field_accuracy.csv"))

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = DocxPt(11)

    NAVY = DocxRGB(0x1B, 0x36, 0x5D)
    BLUE = DocxRGB(0x2E, 0x75, 0xB6)

    def _h1(text):
        p = doc.add_heading(text, level=1)
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.color.rgb = NAVY
        return p

    def _h2(text):
        p = doc.add_heading(text, level=2)
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.color.rgb = BLUE
        return p

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = t.add_run("KỊCH BẢN BẢO VỆ TIỂU LUẬN CHUYÊN NGÀNH TRƯỚC HỘI ĐỒNG\n")
    r1.bold = True
    r1.font.size = DocxPt(16)
    r1.font.color.rgb = NAVY
    r2 = t.add_run(
        "Đề tài: Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu (HCMUTE DocAI)\n"
        "GVHD: TS. Bùi Mạnh Quân  |  SVTH: Nguyễn Bách Tùng (23110166), Nguyễn Hưng Nguyên (23110035), Trần Cẩm Long (23110122)"
    )
    r2.font.size = DocxPt(10.5)

    # PHẦN 1: PHÂN CÔNG 15 PHÚT
    _h1("1. Phân công trình bày trước Hội đồng (tổng thời lượng ~15 phút)")
    tb = doc.add_table(rows=4, cols=4)
    tb.style = "Table Grid"
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["Thành viên", "Slide phụ trách", "Thời lượng", "Phần việc & trọng tâm trình bày"]):
        tb.rows[0].cells[i].text = h
        tb.rows[0].cells[i].paragraphs[0].runs[0].bold = True
    for ri, row in enumerate([
        ("Nguyễn Bách Tùng (Nhóm trưởng)", "Slide 1 – Slide 6", "~4.5 phút", "Đặt vấn đề, mục tiêu & RQ1–RQ5, kiến trúc tổng thể 5 tầng, dữ liệu & chống rò rỉ 3 tầng, tiền xử lý CamScanner & căn cột cv2."),
        ("Nguyễn Hưng Nguyên", "Slide 7 – Slide 11", "~5.5 phút", "Huấn luyện học sâu YOLOv11n (2 giai đoạn) & kết quả RQ2, Fine-tuning VietOCR VGG-Transformer & kết quả RQ1, kiểm thử mù 3 tầng (RQ3) & quy chuẩn đầu vào."),
        ("Trần Cẩm Long", "Slide 12 – Slide 17", "~5.0 phút", "Rule Engine 60 ca biên + phân tích lỗi, thực nghiệm bấm giờ HITL 90 lượt thật (RQ4), benchmark ONNX & End-to-End (RQ5), sản phẩm Web/Live Demo, kết luận & hướng phát triển."),
    ], start=1):
        for ci, val in enumerate(row):
            tb.rows[ri].cells[ci].text = val

    # PHẦN 2: LỜI THOẠI CHI TIẾT 17 SLIDE
    _h1("2. Kịch bản lời thoại chi tiết từng slide (Slide 1 – Slide 17)")
    slide_scripts = [
        ("Slide 1 — Trang bìa (Nguyễn Bách Tùng — ~30 giây)",
         "“Kính chào Quý Thầy/Cô trong Hội đồng bảo vệ Tiểu luận chuyên ngành. Em là Nguyễn Bách Tùng, đại diện nhóm cùng hai bạn Nguyễn Hưng Nguyên và Trần Cẩm Long, dưới sự hướng dẫn của TS. Bùi Mạnh Quân. Hôm nay nhóm em xin trình bày đề tài: Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu — HCMUTE DocAI.”"),
        ("Slide 2 — Đặt vấn đề và động lực thực tiễn (Nguyễn Bách Tùng — ~45 giây)",
         "“Tại Phòng Đào tạo HCMUTE, mỗi học kỳ tiếp nhận lượng lớn đơn học vụ thuộc 9 nhóm biểu mẫu T01–T09 cùng bảng điểm sinh viên T10. Việc đối chiếu thủ công từng mã môn, tín chỉ, quy đổi thang điểm 10–4–chữ, chữ ký, mộc đỏ và tính nhất quán tên trường theo mốc chuyển đổi 01/01/2026 rất tốn thời gian và dễ sai sót. Bài toán DocAI tiếng Việt đặt ra 3 thách thức lớn: bố cục đa dạng, khoảng cách miền giữa file số và ảnh chụp giấy, cùng yêu cầu an toàn pháp lý tuyệt đối không để lọt hồ sơ vi phạm.”"),
        ("Slide 3 — Mục tiêu và 5 câu hỏi nghiên cứu (Nguyễn Bách Tùng — ~45 giây)",
         "“Nhóm đặt mục tiêu xây dựng trọn bộ hệ thống học sâu đầu-cuối cho cả 10 nhóm biểu mẫu T01–T10, xoay quanh 5 câu hỏi nghiên cứu: RQ1 đánh giá hiệu quả tinh chỉnh VietOCR trên miền học vụ HCMUTE; RQ2 đánh giá thích nghi miền cho YOLOv11n; RQ3 đánh giá tổng quát hóa trên kiểm thử mù 3 tầng; RQ4 đánh giá độ an toàn quy chế của Rule Engine và vai trò HITL; và RQ5 đo tốc độ triển khai ONNX trên CPU và GPU.”"),
        ("Slide 4 — Kiến trúc tổng thể 5 tầng (Nguyễn Bách Tùng — ~1 phút)",
         "“Kiến trúc hệ thống gồm 5 tầng độc lập: Tầng 1 tiền xử lý tài liệu kiểu CamScanner; Tầng 2 phát hiện bố cục bằng YOLOv11n kết hợp nhận diện dấu hiệu chữ ký và mộc đỏ; Tầng 3 nhận dạng chữ tiếng Việt bằng VietOCR fine-tuned và căn cột bảng điểm OpenCV; Tầng 4 thẩm định quy chế bằng Rule Engine tất định; và Tầng 5 giao diện Web Streamlit tích hợp HITL. Điểm cốt lõi của kiến trúc là tách bạch tầng AI xác suất khỏi tầng luật tất định để khi AI không chắc chắn, hệ thống tự động gắn cờ chuyển kiểm tra thủ công thay vì tự kết luận sai.”"),
        ("Slide 5 — Bộ dữ liệu và chiến lược chống rò rỉ dữ liệu (Nguyễn Bách Tùng — ~1 phút)",
         "“Nhóm xây dựng bộ sinh dữ liệu tự động cho 10 nhóm biểu mẫu và tuân thủ chia tập theo mức văn bản (Document-level Split, 0 trùng hash ở tầng YOLO). Đối với đánh giá cuối, sau khi đóng băng 100% mã nguồn pipeline, nhóm tách bạch 3 tầng: Tầng 1 gồm 30 hồ sơ mới hoàn toàn dạng tài liệu số (BTEST_001–030, seed 20261123, loại trừ 100% 140 MSSV, 128 họ tên, 117 SĐT tập cũ & thực địa, chạy đúng 1 lần); Tầng 2 mô phỏng nhiễu quét nhẹ trên chính 30 hồ sơ mới đó; và Tầng 3 là 30 tờ giấy thật chụp tay (FTEST_001–030) đóng vai trò khảo sát khoảng cách miền.”"),
        ("Slide 6 — Tiền xử lý kiểu CamScanner và căn cột bảng điểm cv2 (Nguyễn Bách Tùng — ~1 phút)",
         "“Trước khi đưa ảnh vào mạng học sâu, tầng tiền xử lý tự động xoay EXIF, tìm 4 góc giấy, nắn phẳng phối cảnh và tẩy bóng đổ Magic Color trong khi vẫn bảo toàn kênh màu đỏ mộc và mực xanh chữ ký, giúp mộc đỏ đạt 27/27 (100%) trên cả 3 tầng. Riêng với bảng điểm T10 in A4, do cột Tên môn hẹp và xuống nhiều dòng làm lệch tỷ lệ cột mặc định, nhóm bổ sung thuật toán Sobel X kết hợp mở hình thái dọc tìm đúng 11 vạch chia 10 cột thực tế, giúp 3 bảng điểm giấy quét từng trang khớp điểm 84.8%–96.2% mà không suy giảm trên ảnh cổng đào tạo. Sau đây bạn Nguyễn Hưng Nguyên sẽ trình bày chi tiết quá trình huấn luyện 2 mô hình học sâu và kết quả thực nghiệm.”"),
        ("Slide 7 — Huấn luyện học sâu (1/2): YOLOv11n Layout Detection & Domain Adaptation (Nguyễn Hưng Nguyên — ~1 phút 15 giây)",
         "“Kính thưa Hội đồng, về phần huấn luyện học sâu thứ nhất cho bài toán phát hiện bố cục tài liệu, nhóm chọn kiến trúc YOLOv11n (nhẹ, phù hợp triển khai văn phòng, có đối chứng với YOLOv8n) và huấn luyện theo chiến lược 2 giai đoạn trên Kaggle GPU T4 16GB. Ở giai đoạn 1, nhóm huấn luyện nền trên tài liệu chuẩn với 50 epochs, imgsz = 1024, batch = 16, tối ưu hóa AdamW với lr0 = 0.001 và dừng sớm patience = 12. Sang giai đoạn 2 — thích nghi miền (Domain Adaptation) trên ảnh chụp thực tế — nhóm nâng độ phân giải lên imgsz = 1280 để bảo toàn chi tiết các ô chữ nhỏ như điểm số, tín chỉ và mã môn; dùng 50 epochs, patience = 15, batch = 8, AdamW với lr0 = 0.0008, lrf = 0.01 và weight_decay = 0.0005. Đặc biệt, khác với bài toán ảnh tự nhiên, với tài liệu hành chính nhóm giới hạn góc xoay degrees = 4.0 độ và hạ mosaic xuống 0.3 để không làm gãy cấu trúc hàng cột. Biểu đồ đường cong huấn luyện cho thấy các hàm loss box, cls, dfl đều giảm mượt và hội tụ ổn định.”"),
        ("Slide 8 — Kết quả YOLOv11n Domain Adaptation — RQ2 (Nguyễn Hưng Nguyên — ~1 phút)",
         "“Trả lời cho RQ2, so với mô hình Zero-shot, sau khi tinh chỉnh Domain Adaptation, mAP@0.5 tăng mạnh từ 10.53% lên 34.72% (+24.19%), Recall tăng từ 14.89% lên 34.11% (+19.22%) và Precision tăng từ 29.19% lên 40.48% (+11.29%). Các trường định danh chính đạt kết quả tốt như khoa 65.9%, ngày sinh 63.8%, ngành 63.7%, họ tên 59.4%, MSSV 48.2%; còn các ô bảng siêu nhỏ được bổ trợ bằng bộ căn lưới đường kẻ dọc OpenCV để đảm bảo độ chính xác đầu-cuối.”"),
        ("Slide 9 — Huấn luyện học sâu (2/2): Fine-tuning VietOCR VGG-Transformer — RQ1 (Nguyễn Hưng Nguyên — ~1 phút 15 giây)",
         "“Mô hình học sâu thứ hai của hệ thống là VietOCR sử dụng kiến trúc VGG19-BN làm bộ trích xuất đặc trưng hình ảnh kết hợp Transformer Encoder-Decoder có cơ chế Multi-Head Attention để giải mã chuỗi ký tự tiếng Việt có dấu. Do mô hình pre-trained gốc thường đọc nhầm các chuỗi đặc thù của HCMUTE như mã học phần, tên môn kỹ thuật và điểm thập phân, nhóm tiến hành fine-tuning trên Kaggle GPU với 12.000 iterations (tương đương khoảng 28 epochs), batch_size = 32, lịch học OneCycleLR với max_lr = 1e-4 và pct_start = 0.1. Trong quá trình huấn luyện, train loss giảm đều từ 1.274 xuống 0.500 và checkpoint tốt nhất đạt valid loss 0.630 (acc full seq 85.53%, acc per char 87.34%). Đánh giá độc lập cho RQ1 trên 867 mẫu kiểm thử cho thấy tỷ lệ khớp chính xác tuyệt đối (Exact Match) tăng mạnh từ 51.67% lên 69.78% (+18.11%, tăng thêm 157 mẫu đúng tuyệt đối từ 448 lên 605/867 mẫu), đồng thời tỷ lệ lỗi ký tự CER giảm từ 50.62% xuống 42.98% (-7.64%).”"),
        ("Slide 10 — Kết quả kiểm thử mù đầu-cuối 3 tầng — RQ3 (Nguyễn Hưng Nguyên — ~1 phút)",
         "“Khi kết hợp trọn bộ pipeline đóng băng và chạy kiểm thử mù đúng 1 lần duy nhất cho RQ3 trên 30 hồ sơ mới BTEST_001–030: ở Tầng 1 tài liệu số (frozen_clean), thẩm định trước HITL đạt 20/30 (66.67%) và chính xác cấp trường đạt 529/704 (75.14%). Ở Tầng 2 mô phỏng nhiễu quét nhẹ (frozen_simscan), thẩm định đạt 18/30 (60.00%) và cấp trường đạt 520/704 (73.86%) — chỉ giảm 1.28% dưới nhiễu quét, chữ ký và mộc đỏ giữ vững 27/27 (100%).”"),
        ("Slide 11 — Phân tích khoảng cách miền Tầng 3 và quy chuẩn đầu vào (Nguyễn Hưng Nguyên — ~45 giây)",
         "“Ở Tầng 3 (stress-test trên 30 ảnh chụp tay có bóng đổ và cong giấy), thẩm định trước HITL tăng từ 2/30 lên 8/30 (26.67%), FAR vẫn 0.00% và mộc đỏ đạt 100%, nhưng cấp trường chỉ đạt 52.15%. Từ khoảng cách miền rõ rệt này, nhóm đề xuất quy chuẩn triển khai thực tế: đơn giấy quét bằng máy scan/app CamScanner, bảng điểm nộp trực tiếp file xuất từ cổng sinh viên, kết hợp hậu kiểm HITL. Sau đây bạn Trần Cẩm Long sẽ trình bày về Rule Engine, ONNX và Demo sản phẩm.”"),
        ("Slide 12 — Rule Engine 60 ca biên & phân tích lỗi đầu-cuối — RQ4 (1/2) (Trần Cẩm Long — ~1 phút)",
         "“Kính thưa Hội đồng, trả lời cho RQ4: khi kiểm thử độc lập Rule Engine trên 60 kịch bản biên (5 nhóm luật R1x–R5x), hệ thống đạt 60/60 (100%), với FAR = 0.00% (0/42 ca vi phạm bị lọt) và FRR = 0.00%. Trên tập Blind Test đầu-cuối mới, nhóm báo cáo trung thực 1 ca lọt lỗi ở BTEST_011 (gài SĐT 8 số trên mẫu T04) do OCR bỏ trống trường SĐT khiến luật R1A chưa kích hoạt; riêng ca BTEST_020 (MSSV 7 số) bị chặn chính xác INVALID. Ngoài ra, nhóm cũng bóc tách minh bạch 3 nhóm cảnh báo bảo thủ phát hiện trong thực nghiệm HITL là lỗi đọc nhầm '@' thành '0' trên T03 rò chữ 'hcmute' vào luật R1B, danh mục CTĐT mẫu chưa có ENGL430437/530537 trên T07 và đặc thù phôi T06 không in ô MSSV.”"),
        ("Slide 13 — Thực nghiệm bấm giờ HITL đối chứng chéo 90 lượt thật — RQ4 (2/2) (Trần Cẩm Long — ~1 phút 15 giây)",
         "“Để đo định lượng công thái học khách quan nhất, nhóm xây dựng công cụ bấm giờ tự động 5 giai đoạn và hoàn tất 90 lượt đo thực tế với 3 người độc lập (45 lượt thủ công + 45 lượt AI+HITL, chia chéo 2 tập tách biệt, 0 vi phạm Memory Bias). Kết quả chỉ ra hai phát hiện rất đáng giá: thứ nhất, thời gian thao tác trực tiếp của con người (Rà soát + Sửa + Xác nhận) giảm mạnh 66.11% theo trung vị (từ 105.50 giây xuống 35.75 giây) và ổn định trên cả 3 người (-59% đến -71%), với 98.21% ô tự động và chỉ cần sửa trung bình 0.56 ô/hồ sơ; còn tổng thời gian đồng bộ giảm 13.42% (105.71s → 91.52s) là do người đo ngồi chờ AI chạy đồng bộ trung bình 58.5 giây — nút thắt này dễ dàng xóa bỏ bằng hàng đợi chạy nền bất đồng bộ. Thứ hai, về an toàn quy chế: trên hồ sơ gài lỗi FTEST_021 (MSSV chỉ có 7 số), nhập tay thủ công bỏ sót 2/2 lượt và duyệt sai thành VALID, trong khi AI+HITL chặn đúng 3/3 lượt vi phạm (FAR = 0.00%).”"),
        ("Slide 14 — Tối ưu hóa ONNX Runtime và benchmark phần cứng — RQ5 (Trần Cẩm Long — ~45 giây)",
         "“Trả lời cho RQ5, nhóm export YOLOv11n sang ONNX (9.95 MB) và đo lặp 50 lần trên GPU RTX 3050 Ti và CPU Core i5-12500H. Ở imgsz = 640, ONNX đạt 10.67 ms (93.7 FPS, nhanh hơn 1.81×) trên GPU và 43.24 ms (23.1 FPS, nhanh hơn 2.47×) trên CPU; ở imgsz = 1280, ONNX CPU đạt 208.97 ms (1.22×). Kiểm chứng độ trung thực cho thấy 98/98 hộp biên khớp 100.0% (Mean IoU = 1.000, sai lệch xác suất ≤ 3×10⁻⁶). Độ trễ toàn quy trình End-to-End thực tế là 8.06–15.67 giây trên GPU và 28.77–80.20 giây trên CPU do VietOCR xử lý tuần tự nhiều dòng.”"),
        ("Slide 15 — Sản phẩm Web App Streamlit và kịch bản Demo (Trần Cẩm Long — ~45 giây)",
         "“Toàn bộ hệ thống được tích hợp trên Web App Streamlit 4 tab kèm công cụ bấm giờ HITL và đóng gói chạy 1-click qua run_app.bat hoàn toàn cục bộ không cần mạng. Nếu Quý Hội đồng cho phép, nhóm xin phép demo trực tiếp 3 kịch bản: đơn hợp lệ, hồ sơ gài lỗi MSSV 7 số bị chặn INVALID + chuyển HITL, và bảng điểm nhiều học kỳ.”"),
        ("Slide 16 & 17 — Kết luận, hạn chế, hướng phát triển và Cảm ơn (Trần Cẩm Long — ~1 phút)",
         "“Tóm lại, qua 8 tuần nhóm đã hoàn thiện trọn vẹn hệ thống HCMUTE DocAI cho 10 nhóm biểu mẫu, huấn luyện thành công 2 mô hình học sâu YOLOv11n Domain Adaptation và VietOCR fine-tuned, kiểm chứng mù 3 tầng không rò rỉ, xác minh 60/60 ca biên Rule Engine và hoàn tất thực nghiệm 90 lượt HITL thật chứng minh giảm 66.11% công sức người cùng 0% lọt vi phạm. Nhóm cũng trình bày thẳng thắn các hạn chế về ảnh chụp cầm tay, chờ AI đồng bộ 58.5s và lộ trình tối ưu bằng hàng đợi bất đồng bộ + gom lô VietOCR ONNX. Nhóm xin trân trọng cảm ơn Quý Thầy/Cô trong Hội đồng và kính mong nhận được các câu hỏi phản biện ạ!”"),
    ]
    for h, txt in slide_scripts:
        _h2(h)
        p = doc.add_paragraph(txt)
        p.paragraph_format.space_after = DocxPt(5)

    # PHẦN 3: CHECKLIST DEMO & BIỂU ĐỒ TRA CỨU NHANH
    _h1("3. Checklist chuẩn bị Live Demo và các biểu đồ thực chứng")
    for item in [
        "1. Khởi động sẵn Web App (`run_app.bat` hoặc `streamlit run app.py`) trước giờ bảo vệ 10 phút để YOLO và VietOCR đã nạp sẵn vào RAM/VRAM, đồng thời chuẩn bị sẵn 1 video màn hình Live Demo dự phòng (~2 phút).",
        "2. Chuẩn bị sẵn 3 file mẫu trong thư mục dễ chọn: (a) đơn hợp lệ (`BTEST_002.png` hoặc `BTEST_025.png`), (b) đơn gài lỗi MSSV 7 số (`BTEST_020.png` hoặc `FTEST_021` → chặn INVALID), (c) bảng điểm cổng đào tạo (`transcript_sample_046.png` hoặc `BTEST_028.png`).",
        "3. Trong khi demo, chỉ rõ: khung phát hiện YOLO, kết quả chữ ký/mộc đỏ, bảng chỉnh sửa HITL trực tiếp, khả năng tái thẩm định tức thì của Rule Engine và Tab 4 Dashboard thực nghiệm (đã cập nhật 90 lượt HITL thật).",
    ]:
        doc.add_paragraph(item)

    for ch_path, ch_w in [(CHART_CURVES, 5.8), (CHART_DA, 5.6), (CHART_VIETOCR, 5.6), (CHART_FIELDS, 6.0), (CHART_HITL, 6.0)]:
        if os.path.exists(ch_path):
            doc.add_picture(ch_path, width=DocxInches(ch_w))

    # Bảng tổng hợp 3 tầng
    def _fmt(df, key):
        row = df.loc[df["Ma_Truong"] == key]
        return "-" if row.empty else f"{row['So_Dung_Tren_Tong'].iloc[0]} ({row['Exact_Match_%'].iloc[0]:.2f}%)"

    ts = doc.add_table(rows=8, cols=4)
    ts.style = "Table Grid"
    ts.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["Chỉ số", "Tầng 1 (frozen_clean)", "Tầng 2 (frozen_simscan)", "Tầng 3 (real_scanned)"]):
        ts.rows[0].cells[i].text = h
        ts.rows[0].cells[i].paragraphs[0].runs[0].bold = True
    for ri, vals in enumerate([
        ("Thẩm định trước HITL", "20/30 (66.67%)", "18/30 (60.00%)", "8/30 (26.67%)"),
        ("Chính xác cấp trường", _fmt(df_clean, "OVERALL"), _fmt(df_sim, "OVERALL"), _fmt(df_real, "OVERALL")),
        ("FAR đầu-cuối (Rule Engine độc lập: 0.00%)", "1/2 (50.00%)", "1/2 (50.00%)", "0/2 (0.00%)"),
        ("MSSV", _fmt(df_clean, "student_id"), _fmt(df_sim, "student_id"), _fmt(df_real, "student_id")),
        ("Họ và tên", _fmt(df_clean, "student_name"), _fmt(df_sim, "student_name"), _fmt(df_real, "student_name")),
        ("Số điện thoại", _fmt(df_clean, "phone"), _fmt(df_sim, "phone"), _fmt(df_real, "phone")),
        ("Chữ ký / Mộc đỏ", "27/27 (100%) / 27/27 (100%)", "27/27 (100%) / 27/27 (100%)", "19/27 (70.37%) / 27/27 (100%)"),
    ], start=1):
        for ci, v in enumerate(vals):
            ts.rows[ri].cells[ci].text = v

    doc.add_paragraph("")
    _h2("Bảng tóm tắt nhanh Thực nghiệm bấm giờ HITL 90 lượt thật (N = 3, 0 Memory Bias)")
    th = doc.add_table(rows=6, cols=4)
    th.style = "Table Grid"
    th.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["Chỉ tiêu", "Thủ công (MANUAL, n=45)", "AI + HITL (n=45)", "Mức cải thiện"]):
        th.rows[0].cells[i].text = h
        th.rows[0].cells[i].paragraphs[0].runs[0].bold = True
    for ri, vals in enumerate([
        ("Công sức thao tác người — Trung vị", "105.50 giây", "35.75 giây", "Giảm 66.11% (-61.91% TB)"),
        ("Tổng thời gian gồm chờ AI đồng bộ — Trung vị", "105.71 giây", "91.52 giây (AI 58.5s TB)", "Giảm 13.42% (đồng bộ)"),
        ("Tỷ lệ ô tự động không cần sửa", "0.00% (gõ tay 100%)", "98.21% (1.368/1.393 ô)", "Chỉ sửa TB 0.56 ô/hồ sơ"),
        ("Hồ sơ Zero-edit (không cần sửa)", "0 / 45 (0.00%)", "31 / 45 (68.89%)", "Rà soát mắt TB 32.23s"),
        ("Chặn vi phạm thật (FTEST_012, FTEST_021)", "Lọt 2/2 lượt FTEST_021", "Chặn 3/3 (FAR = 0.00%)", "Loại trừ bỏ sót do mắt người"),
    ], start=1):
        for ci, v in enumerate(vals):
            th.rows[ri].cells[ci].text = v

    # PHẦN 4: 12 CÂU HỎI PHẢN BIỆN HỘI ĐỒNG
    _h1("4. Bộ 12 câu hỏi phản biện Hội đồng dự kiến và cách trả lời chuẩn mực")
    qa_pairs = [
        ("Câu 1: Tại sao nhóm chọn YOLOv11n + VietOCR thay vì dùng một mô hình VLM/LLM lớn như GPT-4o hay Gemini?",
         "Trả lời: Dạ có 3 lý do thực tế tại môi trường đại học: (1) Bảo mật dữ liệu cá nhân sinh viên (MSSV, bảng điểm, SĐT) cần chạy cục bộ on-premise, không đẩy lên cloud bên thứ ba; (2) Chi phí vận hành bằng 0, chạy được trên máy văn phòng không GPU nhờ ONNX Runtime; (3) Tính tất định và khả năng giải trình: mọi phán quyết quy chế đều có mã luật rõ ràng (R10, R44, R49...), tránh hiện tượng ảo giác của LLM."),
        ("Câu 2: Tại sao fine-tuning VietOCR làm Exact Match tăng +18.11% (51.67% → 69.78%) nhưng WER lại nhích nhẹ +0.64%?",
         "Trả lời: Dạ, trên tập 867 mẫu kiểm thử học vụ, nhiều mẫu chỉ gồm 1 chuỗi liền không có dấu cách (như mã học phần ENGL130137, MSSV 8 số, điểm 8.5). Chỉ cần sửa đúng toàn bộ ký tự của 157 mẫu ngắn đó thì Exact Match tăng mạnh (+18.11%) và CER giảm sâu (-7.64%), trong khi một số tên môn học dài bị tách/gộp dấu cách làm WER dao động nhẹ (+0.64%). Vì nghiệp vụ học vụ yêu cầu đúng tuyệt đối từng ký tự MSSV/mã môn/điểm số nên Exact Match và CER là hai chỉ số quyết định."),
        ("Câu 3: Tại sao khi train Domain Adaptation cho YOLOv11n lại đặt mosaic = 0.3 và degrees = 4.0 độ?",
         "Trả lời: Dạ, khác với ảnh tự nhiên (xe cộ, người), tài liệu hành chính có cấu trúc hàng/cột chặt chẽ. Nếu giữ mosaic = 1.0 mặc định hoặc xoay góc lớn sẽ cắt đứt các bảng biểu và làm hỏng tương quan không gian giữa nhãn và giá trị. Hạ mosaic = 0.3 và giới hạn xoay 4 độ giúp mô hình học được độ nghiêng thực tế khi chụp cầm tay mà không làm nhiễu cấu trúc bố cục."),
        ("Câu 4: Tại sao mAP@0.5 của YOLOv11n sau Domain Adaptation mới đạt 34.72%?",
         "Trả lời: Dạ, mAP@0.5 trung bình bị kéo thấp chủ yếu bởi các lớp ô bảng rất nhỏ và dày đặc (credits 1.7%, course_code 12.5%, course_name 13.2%), trong khi các trường định danh cốt lõi đạt khá cao (faculty 65.9%, dob 63.8%, major 63.7%, student_name 59.4%, student_id 48.2%). Chính vì vậy nhóm kết hợp thêm bộ căn cột đường kẻ dọc OpenCV cho bảng điểm thay vì phụ thuộc hoàn toàn vào hộp biên YOLO."),
        ("Câu 5: Tại sao trên ảnh chụp camera cầm tay (Tầng 3) chỉ đạt 8/30 (26.67%)?",
         "Trả lời: Dạ, đây là stress-test trên ảnh chụp camera tay dính mặt bàn, bóng đổ, cong giấy và 3 bảng điểm đa trang ghép dọc chưa qua quét từng trang. Kết quả này minh chứng định lượng khoảng cách miền để đề xuất quy chuẩn đầu vào thực tế: đơn giấy quét qua máy scan/app CamScanner và bảng điểm nộp file xuất trực tiếp — khi đạt chuẩn scan nhẹ (Tầng 2), cấp trường đạt 73.86% và chữ ký/mộc đỏ đạt 100%."),
        ("Câu 6: Tại sao Rule Engine báo FAR = 0.00% nhưng trên Blind Test mới lại có FAR = 1/2 (50%)?",
         "Trả lời: Dạ, nhóm tách bạch rõ hai tầng: ở tầng Rule Engine độc lập (60 ca biên), khi nhận đủ đầu vào thì 0/42 ca vi phạm bị lọt (FAR = 0.00%). Trên tập Blind Test đầu-cuối chỉ có 2 ca gài lỗi: BTEST_020 (MSSV 7 số) bị chặn đúng INVALID, còn BTEST_011 (gài SĐT 8 số trên T04) bị lọt vì OCR bỏ trống trường SĐT khiến luật định dạng SĐT không kích hoạt. Do mẫu số nhỏ (n = 2) nên 1 ca cho tỷ lệ 50%, và nhóm báo cáo trung thực thay vì sửa code ngược trên tập mù."),
        ("Câu 7: Hệ thống có phát hiện được chữ ký giả hay con dấu giả không?",
         "Trả lời: Dạ không ạ. Nhóm định nghĩa rõ phạm vi là 'Phát hiện dấu hiệu nét mực chữ ký (Signature Presence Detection)' và 'Dấu hiệu mộc đỏ', tức kiểm tra hồ sơ có bị thiếu chữ ký/mộc ở các vị trí bắt buộc hay không. Việc giám định thật-giả thuộc thẩm quyền chuyên viên qua bước hậu kiểm HITL."),
        ("Câu 8: Hệ thống xử lý giai đoạn đổi tên trường (01/01/2026) như thế nào?",
         "Trả lời: Dạ, Rule Engine lưu nguyên văn tên trường trích xuất (Raw Text), chuẩn hóa về thực thể HCMUTE (Canonical Entity), rồi đối chiếu với ngày lập hồ sơ: trước 01/01/2026 chấp nhận tên cũ (ĐH SPKT TP.HCM); từ 01/01/2026 trở đi nếu vẫn dùng phôi tên cũ hoặc thiếu ngày lập thì tự động cảnh báo và chuyển HITL."),
        ("Câu 9: Làm sao chứng minh tập kiểm thử mù BTEST_001–030 không bị rò rỉ dữ liệu?",
         "Trả lời: Dạ, script run_frozen_blind_test_v2.py dùng seed độc lập 20261123, nạp danh sách loại trừ toàn bộ 140 MSSV, 128 họ tên và 117 SĐT của các tập train/val lẫn tập thực địa trước khi sinh; đồng thời mã nguồn và trọng số YOLO/VietOCR đều đóng băng 100% và chỉ chạy đánh giá đúng 1 lần duy nhất."),
        ("Câu 10: ONNX tăng tốc 2.47 lần trên CPU, vậy tại sao tổng thời gian xử lý 1 hồ sơ vẫn mất vài giây đến vài chục giây?",
         "Trả lời: Dạ, 2.47 lần là mức tăng tốc riêng của bước phát hiện bố cục YOLOv11n (giảm từ 106.83 ms xuống 43.24 ms ở imgsz = 640). Còn tổng thời gian End-to-End (8.06–15.67s GPU / 28.77–80.20s CPU) bao gồm tiền xử lý ảnh độ phân giải cao và chạy tuần tự bộ giải mã Transformer của VietOCR trên hàng chục dòng chữ/ô môn học. Nhóm đã đo tách bạch rõ hai chỉ số này."),
        ("Câu 11: Trong thực nghiệm 90 lượt HITL, tại sao tổng thời gian chỉ giảm 13.42% (105.71s → 91.52s) trong khi nhóm báo giảm tới 66.11% công sức con người?",
         "Trả lời: Dạ, công cụ bấm giờ thực thi AI đồng bộ ngay trong phiên đo nên người kiểm thử phải ngồi chờ máy chạy trung bình 58.5 giây/hồ sơ (chiếm 59.6% tổng thời gian AI_HITL) trước khi màn hình rà soát hiện ra. Khi tách riêng thời gian con người thực sự làm việc (Rà soát 29.0s + Sửa 8.1s + Xác nhận 2.1s = 39.2s TB / 35.75s trung vị) so với nhập tay thủ công (105.50s trung vị), công sức người giảm tới 66.11%. Khi triển khai thực tế tại Phòng Đào tạo, chỉ cần cho AI chạy nền bất đồng bộ (Async Worker Queue) ngay khi sinh viên nộp hồ sơ online thì chuyên viên mở danh sách là duyệt ngay, triệt tiêu hoàn toàn 58.5 giây chờ."),
        ("Câu 12: Tại sao độ chính xác khớp Independent GT sau HITL là 27/45 (60.0%) thấp hơn MANUAL 38/45 (84.4%)?",
         "Trả lời: Dạ, đây là con số nhóm báo cáo hoàn toàn trung thực và đã bóc tách đủ 18 ca lệch: trong đó có 5 ca thuộc mẫu T06_BAN_SAO_SO_GOC (bản in giấy không có ô MSSV nên AI và người đều để trống), 12 ca phát cảnh báo bảo thủ WARNING do 2 lỗi phần mềm nhỏ đã định vị ([R17]/[R1B] khi OCR nhầm '@' thành '0' trên T03 và [R41] thiếu 2 mã ENGL430437/ENGL530537 trong từ điển CTĐT mẫu trên T07), và chỉ 1 ca người đo quên sửa. Quan trọng nhất là về độ an toàn: MANUAL bỏ sót 2/2 lượt lỗi MSSV 7 chữ số trên FTEST_021 và duyệt nhầm thành VALID, còn AI+HITL chặn chính xác 3/3 lượt vi phạm thật (FAR = 0.00%)."),
    ]
    for q, a in qa_pairs:
        _h2(q)
        p = doc.add_paragraph(a)
        p.paragraph_format.space_after = DocxPt(5)

    doc.save(output_path)
    print(f"✅ Đã xuất Kịch bản bảo vệ Hội đồng Word (17 slide + 90 lượt HITL thật + 12 Q&A) tại: {output_path}")


def main():
    build_defense_pptx(OUT_PPTX)
    build_defense_docx(OUT_DOCX)
    if os.path.exists(DEMO_DIR):
        for src in [OUT_PPTX, OUT_DOCX]:
            shutil.copy2(src, os.path.join(DEMO_DIR, os.path.basename(src)))
        print(f"✅ Đã đồng bộ Slide và Kịch bản bảo vệ Hội đồng sang: {DEMO_DIR}")


if __name__ == "__main__":
    main()
