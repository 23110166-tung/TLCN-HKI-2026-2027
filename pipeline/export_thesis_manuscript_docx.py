# -*- coding: utf-8 -*-
"""
Xuất cuốn Bản thảo Báo cáo Tiểu luận Chuyên ngành AI hoàn chỉnh (Đồng bộ số liệu Tuần 1–8):
    Ban_Thao_Tieu_Luan_Chuyen_Nganh_AI_HCMUTE.docx

Toàn bộ số liệu định lượng, bảng biểu và 6 hình ảnh biểu đồ được nạp/đối chiếu trực tiếp từ
các tệp kết quả thực nghiệm đã kiểm chứng trong HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2/
và HCMUTE_VietOCR_Finetuned_Artifacts/, đảm bảo nhất quán 100% giữa văn bản, bảng số liệu và hình vẽ.
"""

import os
import sys
import shutil
import docx
from docx import Document
from docx.shared import Cm, Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
VIETOCR_DIR = os.path.join(BASE_DIR, "HCMUTE_VietOCR_Finetuned_Artifacts")
DEMO_DIR = os.path.join(BASE_DIR, "HCMUTE_DocAI_Demo_Package")

OUT_DOCX = os.path.join(BASE_DIR, "Ban_Thao_Tieu_Luan_Chuyen_Nganh_AI_HCMUTE.docx")

IMG_VIETOCR = os.path.join(VIETOCR_DIR, "vietocr_comparison_chart.png")
IMG_DA = os.path.join(ART_DIR, "domain_adaptation_comparison_chart.png")
IMG_CURVES = os.path.join(ART_DIR, "training_results_curves.png")
IMG_FIELDS = os.path.join(ART_DIR, "week7_field_accuracy_3tiers.png")
IMG_TIERS = os.path.join(ART_DIR, "week7_verdict_3tiers_overview.png")
IMG_HITL = os.path.join(ART_DIR, "week8_hitl_90trials_analysis.png")

NAVY_HEX = "1B365D"
BLUE_HEX = "2E4A7D"
LIGHT_BG_HEX = "EEF3FA"
ZEBRA_HEX = "F7F9FC"
CALLOUT_BG_HEX = "F0F5FC"
BORDER_HEX = "C5D1E0"

NAVY = RGBColor(0x1B, 0x36, 0x5D)
BLUE = RGBColor(0x2E, 0x4A, 0x7D)
TEXT_DARK = RGBColor(0x1F, 0x24, 0x2B)
MUTED = RGBColor(0x4B, 0x55, 0x63)


def _set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, color=BORDER_HEX, sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def _set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def _set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def _add_page_number(footer_paragraph):
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_paragraph.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    run.font.color.rgb = MUTED
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def _setup_document():
    doc = Document()
    sec = doc.sections[0]
    # Khổ giấy A4 chuẩn tiểu luận Việt Nam (21.0 x 29.7 cm), lề trái 3.5 cm đóng gáy
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.5)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.different_first_page_header_footer = True

    # Header & Footer các trang nội dung
    hdr_p = sec.header.paragraphs[0]
    hdr_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hdr_p.add_run("Tiểu luận chuyên ngành AI (GRPR471979) — Hệ thống HCMUTE DocAI")
    hr.font.name = "Times New Roman"
    hr.font.size = Pt(9.5)
    hr.font.italic = True
    hr.font.color.rgb = MUTED

    _add_page_number(sec.footer.paragraphs[0])

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = TEXT_DARK
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(6)
    return doc


def _add_h1(doc, text, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = NAVY
    # Subtle bottom border on chapter banner
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="{NAVY_HEX}"/></w:pBdr>')
    pPr.append(pBdr)
    return p


def _add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13.5)
    r.font.bold = True
    r.font.color.rgb = BLUE
    return p


def _add_h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.italic = True
    r.font.color.rgb = TEXT_DARK
    return p


def _add_body(doc, text, bold_prefix=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(13)
        rb.font.bold = True
        rb.font.color.rgb = TEXT_DARK
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.color.rgb = TEXT_DARK
    return p


def _add_bullet(doc, bold_prefix, text):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.22
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(13)
        rb.font.bold = True
        rb.font.color.rgb = TEXT_DARK
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.color.rgb = TEXT_DARK
    return p


def _add_callout(doc, title, body_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Cm(15.5)
    cell = tbl.cell(0, 0)
    cell.width = Cm(15.5)
    _set_cell_shading(cell, CALLOUT_BG_HEX)
    _set_cell_margins(cell, top=120, bottom=120, left=160, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    _set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(3)
    rt = p.add_run(title + "\n")
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(12.5)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    rb = p.add_run(body_text)
    rb.font.name = "Times New Roman"
    rb.font.size = Pt(12)
    rb.font.color.rgb = TEXT_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def _add_table_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return p


def _add_styled_table(doc, headers, rows, col_widths_cm=None, font_size=10.5, center_cols=None, bold_last_row=False):
    center_cols = set(center_cols or [])
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    _set_row_header(hdr_row)
    _set_row_cant_split(hdr_row)
    for ci, htxt in enumerate(headers):
        cell = hdr_row.cells[ci]
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[ci])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_shading(cell, NAVY_HEX)
        _set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(htxt)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for ri, rdata in enumerate(rows):
        row = tbl.rows[ri + 1]
        _set_row_cant_split(row)
        is_last = bold_last_row and (ri == len(rows) - 1)
        bg = LIGHT_BG_HEX if is_last else (ZEBRA_HEX if ri % 2 == 1 else "FFFFFF")
        for ci, val in enumerate(rdata):
            cell = row.cells[ci]
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_shading(cell, bg)
            _set_cell_margins(cell, top=65, bottom=65, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.font.bold = is_last or (ci == 0 and len(headers) <= 5 and is_last)
            r.font.color.rgb = NAVY if is_last else TEXT_DARK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def _add_figure(doc, img_path, caption, width_cm=15.0):
    if not os.path.exists(img_path):
        print(f"[WARNING] Missing image: {img_path}")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(11.5)
    rc.font.bold = True
    rc.font.italic = True
    rc.font.color.rgb = MUTED


def build_thesis_docx(output_path=OUT_DOCX):
    doc = _setup_document()

    # =========================================================================
    # TRANG BÌA
    # =========================================================================
    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_after = Pt(18)
    r0 = p0.add_run(
        "BỘ GIÁO DỤC VÀ ĐÀO TẠO\n"
        "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP. HỒ CHÍ MINH\n"
        "KHOA CÔNG NGHỆ THÔNG TIN – BỘ MÔN TRÍ TUỆ NHÂN TẠO\n"
        "---o0o---"
    )
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(14)
    r0.font.bold = True
    r0.font.color.rgb = NAVY

    sp1 = doc.add_paragraph()
    sp1.paragraph_format.space_after = Pt(28)

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_after = Pt(16)
    r1 = p1.add_run("BÁO CÁO TIỂU LUẬN CHUYÊN NGÀNH AI\nMÃ MÔN HỌC: GRPR471979")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(17)
    r1.font.bold = True
    r1.font.color.rgb = NAVY

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(10)
    p2.paragraph_format.space_after = Pt(24)
    r2a = p2.add_run("ĐỀ TÀI:\n\n")
    r2a.font.name = "Times New Roman"
    r2a.font.size = Pt(14)
    r2a.font.bold = True
    r2a.font.color.rgb = BLUE
    r2b = p2.add_run(
        "XÂY DỰNG HỆ THỐNG NHẬN DẠNG, TRÍCH XUẤT VÀ KIỂM TRA TÍNH HỢP LỆ\n"
        "CỦA THÔNG TIN TỪ ĐƠN HỌC VỤ VÀ BẢNG ĐIỂM SINH VIÊN BẰNG HỌC SÂU"
    )
    r2b.font.name = "Times New Roman"
    r2b.font.size = Pt(15)
    r2b.font.bold = True
    r2b.font.color.rgb = NAVY

    # Khung thông tin GVHD & Nhóm sinh viên
    info_tbl = doc.add_table(rows=5, cols=2)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_tbl.autofit = False
    info_rows = [
        ("Giảng viên hướng dẫn:", "TS. Bùi Mạnh Quân"),
        ("Sinh viên thực hiện:", ""),
        ("• Nguyễn Bách Tùng", "MSSV: 23110166  (Nhóm trưởng)"),
        ("• Nguyễn Hưng Nguyên", "MSSV: 23110035  (Thành viên)"),
        ("• Trần Cẩm Long", "MSSV: 23110122  (Thành viên)"),
    ]
    for ri, (c1, c2) in enumerate(info_rows):
        row = info_tbl.rows[ri]
        row.cells[0].width = Cm(6.2)
        row.cells[1].width = Cm(7.3)
        for ci, val in enumerate([c1, c2]):
            p = row.cells[ci].paragraphs[0]
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(13)
            r.font.bold = (ri in (0, 1))
            r.font.color.rgb = NAVY if ri in (0, 1) else TEXT_DARK

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_before = Pt(72)
    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run("TP. HỒ CHÍ MINH – THÁNG 11 NĂM 2026")
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(13)
    r3.font.bold = True
    r3.font.color.rgb = NAVY

    # =========================================================================
    # LỜI CAM ĐOAN
    # =========================================================================
    _add_h1(doc, "LỜI CAM ĐOAN", page_break=True)
    _add_body(
        doc,
        "Chúng tôi xin cam đoan đề tài nghiên cứu “Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ của thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu” là công trình nghiên cứu độc lập của nhóm sinh viên dưới sự hướng dẫn khoa học của TS. Bùi Mạnh Quân. "
        "Toàn bộ số liệu, bảng thống kê, kết quả kiểm thử mù (đóng băng mã nguồn và chạy đúng một lần duy nhất) cùng nhật ký bấm giờ thực nghiệm HITL 90 lượt được trình bày trong cuốn báo cáo này là hoàn toàn trung thực, khách quan và có đầy đủ tệp chứng cứ thô đi kèm. "
        "Mọi tài liệu tham khảo và thư viện mã nguồn mở được kế thừa đều đã được trích dẫn rõ ràng theo đúng quy chuẩn học thuật của Trường Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh."
    )
    p_sign = doc.add_paragraph()
    p_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sign.paragraph_format.space_before = Pt(16)
    rs1 = p_sign.add_run("TP. Hồ Chí Minh, ngày 27 tháng 11 năm 2026\n")
    rs1.font.name = "Times New Roman"
    rs1.font.size = Pt(13)
    rs1.font.italic = True
    rs2 = p_sign.add_run("Đại diện nhóm sinh viên thực hiện\n\n\n\nNguyễn Bách Tùng (Nhóm trưởng)")
    rs2.font.name = "Times New Roman"
    rs2.font.size = Pt(13)
    rs2.font.bold = True

    # =========================================================================
    # TÓM TẮT ĐỀ TÀI
    # =========================================================================
    _add_h1(doc, "TÓM TẮT ĐỀ TÀI", page_break=True)
    _add_body(
        doc,
        "Trong bối cảnh chuyển đổi số mạnh mẽ công tác quản lý giáo dục đại học, quy trình tiếp nhận và thẩm định hàng chục ngàn hồ sơ học vụ mỗi năm (gồm 9 nhóm đơn từ T01–T09 như đơn xin nhận điểm I, học cùng lúc hai CTĐT, chuyển hệ, chuyển điểm, bảo lưu, bản sao sổ gốc, chuyển điểm ngoại ngữ, thay thế môn, miễn thi và bảng điểm học tập T10) tại Trường Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (HCMUTE) vẫn phụ thuộc lớn vào thao tác đọc, nhập liệu và dò quy chế thủ công. "
        "Đề tài này thiết kế, huấn luyện và kiểm chứng thực nghiệm hệ thống HCMUTE DocAI theo kiến trúc 5 tầng tách bạch giữa nhận thức xác suất (học sâu) và phán quyết tất định (hệ luật nghiệp vụ):"
    )
    _add_bullet(
        doc,
        "1. Tiền xử lý thích nghi miền và căn cột bảng điểm OpenCV: ",
        "Xây dựng bộ quét ảo (Auto Document Scanner) hỗ trợ xoay EXIF, nắn phẳng phối cảnh 4 góc và tẩy bóng Magic Color, kết hợp thuật toán phát hiện đường kẻ dọc bảng điểm (_detect_transcript_vertical_gridlines dựa trên Sobel X và hình thái học) giúp khử triệt để lỗi lệch cột tín chỉ sang cột điểm số trên bảng điểm in khổ A4."
    )
    _add_bullet(
        doc,
        "2. Phát hiện vùng bố cục (YOLOv11n Domain Adaptation): ",
        "Huấn luyện hai giai đoạn trên Kaggle GPU T4 (huấn luyện nền ở imgsz = 1024 và tinh chỉnh thích nghi miền ở imgsz = 1280 trên ảnh chụp thực tế). Trên tập kiểm thử camera độc lập N = 17 (không rò rỉ dữ liệu), chỉ số mAP@0.5 tăng từ 10.53% lên 34.72% (+24.19%, gấp 3.30 lần), Recall tăng từ 14.89% lên 34.11% (+19.22%) và Precision tăng từ 29.19% lên 40.48% (+11.29%)."
    )
    _add_bullet(
        doc,
        "3. Nhận dạng ký tự quang học tiếng Việt (VietOCR Fine-tuning): ",
        "Tinh chỉnh kiến trúc VGG19-BN + Transformer trong 12.000 iterations (OneCycleLR max_lr = 1e-4) chuyên biệt cho biểu mẫu học vụ HCMUTE. Trên 867 mẫu kiểm thử độc lập, tỷ lệ khớp đúng tuyệt đối (Exact Match) tăng từ 51.67% lên 69.78% (+18.11%, từ 448 lên 605 mẫu) và tỷ lệ lỗi ký tự (CER) giảm từ 50.62% xuống 42.98% (-7.64%)."
    )
    _add_bullet(
        doc,
        "4. Động cơ quy chế học vụ tất định (Academic Rule Engine): ",
        "Triển khai 5 nhóm luật (R1x–R5x, hơn 25 mã luật chi tiết) phủ đủ 10 nhóm biểu mẫu T01–T10, bao gồm chuẩn hóa tên trường lịch sử theo mốc chuyển đổi 01/01/2026. Bộ kiểm thử đơn vị độc lập trên 60 ca biên đạt 60/60 (100.00%), tỷ lệ lọt vi phạm FAR = 0.00% (0/42) và tỷ lệ bác bỏ oan FRR = 0.00% (0/18)."
    )
    _add_bullet(
        doc,
        "5. Đánh giá mù 3 tầng, thực nghiệm HITL 90 lượt và tối ưu hóa ONNX Runtime: ",
        "Trên bộ kiểm thử mù mới hoàn toàn (BTEST_001–030, đóng băng mã nguồn, chạy đúng 1 lần), độ chính xác cấp trường đạt 75.14% (tài liệu số) và 73.86% (mô phỏng quét nhẹ, chỉ giảm -1.28%), dấu hiệu chữ ký và mộc đỏ đạt 27/27 (100%). Trong thực nghiệm bấm giờ đối chứng chéo 90 lượt thực tế (N = 3 người tham gia, 45 lượt thủ công + 45 lượt AI+HITL, 0 vi phạm Memory Bias), công sức thao tác trực tiếp của con người (Rà soát + Sửa + Xác nhận) giảm 66.11% theo trung vị (từ 105.50 giây xuống 35.75 giây) với 98.21% trường tự động (1.368/1.393 ô, trung bình chỉ 0.56 ô cần sửa/hồ sơ). Đặc biệt, AI+HITL chặn 100% lỗi vi phạm (0/3 ca bị lọt), trong khi quy trình nhập tay thủ công bỏ sót lỗi MSSV 7 chữ số trên FTEST_021 ở 2/2 lượt đo. Tối ưu hóa ONNX Runtime tăng tốc riêng tầng YOLOv11n đạt 1.22× (imgsz=1280) đến 2.47× (imgsz=640) trên CPU văn phòng với độ trung thực hộp biên đạt 100.0% (Mean IoU = 1.000)."
    )
    _add_body(
        doc,
        "Document AI, Intelligent Document Processing (IDP), YOLOv11n Domain Adaptation, VietOCR, Academic Rule Engine, Human-in-the-Loop (HITL), Strictly Blind Evaluation, ONNX Runtime, HCMUTE.",
        bold_prefix="Từ khóa: ",
    )

    # =========================================================================
    # DANH MỤC TỪ VIẾT TẮT & DANH MỤC BẢNG BIỂU / HÌNH ẢNH
    # =========================================================================
    _add_h1(doc, "DANH MỤC CÁC TỪ VIẾT TẮT", page_break=True)
    abbr_rows = [
        ("AI / DL", "Artificial Intelligence / Deep Learning (Trí tuệ nhân tạo / Học sâu)"),
        ("CER", "Character Error Rate (Tỷ lệ lỗi ở cấp độ ký tự)"),
        ("CTĐT", "Chương trình đào tạo"),
        ("EM", "Exact Match (Tỷ lệ khớp đúng chuỗi ký tự tuyệt đối 100%)"),
        ("FAR", "False Acceptance Rate (Tỷ lệ chấp thuận sai hồ sơ có vi phạm)"),
        ("FRR", "False Rejection Rate (Tỷ lệ cảnh báo/từ chối nhầm hồ sơ hợp lệ)"),
        ("GT", "Ground Truth (Nhãn chuẩn đối chứng độc lập)"),
        ("HCMUTE", "Trường Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (tiền thân: ĐH Sư phạm Kỹ thuật TP.HCM)"),
        ("HITL", "Human-in-the-Loop (Cơ chế hậu kiểm có sự cộng tác của con người)"),
        ("IDP", "Intelligent Document Processing (Xử lý tài liệu thông minh)"),
        ("mAP", "Mean Average Precision (Độ chính xác trung bình trên các lớp đối tượng)"),
        ("MSSV", "Mã số sinh viên (8 chữ số tại HCMUTE)"),
        ("OCR", "Optical Character Recognition (Nhận dạng ký tự quang học)"),
        ("ONNX", "Open Neural Network Exchange (Định dạng mở tối ưu đồ thị suy luận)"),
        ("PĐT / CTSV", "Phòng Đào tạo / Phòng Công tác Sinh viên"),
        ("PII", "Personally Identifiable Information (Thông tin định danh cá nhân nhạy cảm)"),
        ("WER", "Word Error Rate (Tỷ lệ lỗi ở cấp độ từ)"),
        ("YOLO", "You Only Look Once (Kiến trúc mạng phát hiện đối tượng một giai đoạn)"),
    ]
    _add_styled_table(
        doc,
        ["Từ viết tắt", "Ý nghĩa giải thích đầy đủ"],
        abbr_rows,
        col_widths_cm=[3.4, 12.1],
        font_size=10.5,
        center_cols=[0],
    )

    _add_h2(doc, "Danh mục bảng biểu và hình ảnh chính trong Chương 3")
    toc_figs = [
        ("Bảng 3.1 – Hình 3.1", "Hiệu năng VietOCR Baseline vs Fine-tuned trên 867 mẫu độc lập (RQ1)"),
        ("Bảng 3.2 – Hình 3.2, 3.3", "Hiệu năng YOLOv11n Domain Adaptation và đường cong huấn luyện 50 epochs (RQ2)"),
        ("Bảng 3.3, 3.4 – Hình 3.4, 3.5", "Kết quả kiểm thử mù 3 tầng đầu-cuối (frozen_clean, frozen_simscan, real_scanned)"),
        ("Bảng 3.5", "Kết quả kiểm thử đơn vị 60 ca biên độc lập của Academic Rule Engine"),
        ("Bảng 3.6, 3.7 – Hình 3.6", "Kết quả thực nghiệm bấm giờ HITL đối chứng chéo 90 lượt (N = 3 người tham gia)"),
        ("Bảng 3.8, 3.9", "Benchmark tốc độ YOLOv11n ONNX vs PyTorch, kiểm chứng độ trung thực và độ trễ End-to-End"),
    ]
    _add_styled_table(
        doc,
        ["Ký hiệu", "Nội dung trình bày"],
        toc_figs,
        col_widths_cm=[4.8, 10.7],
        font_size=10.5,
    )

    # =========================================================================
    # PHẦN MỞ ĐẦU
    # =========================================================================
    _add_h1(doc, "PHẦN MỞ ĐẦU", page_break=True)

    _add_h2(doc, "1. Tính cấp thiết của đề tài")
    _add_body(
        doc,
        "Trong tiến trình chuyển đổi số toàn diện giáo dục đại học tại Việt Nam, Trường Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (HCMUTE) mỗi học kỳ phải tiếp nhận và xử lý khối lượng rất lớn hồ sơ học vụ sinh viên tại Phòng Đào tạo, Phòng Công tác Sinh viên và Văn phòng các Khoa. "
        "Các biểu mẫu trải rộng trên 10 nhóm tài liệu đặc thù (T01–T10): Đơn xin nhận và trả điểm I (T01), Đơn đăng ký học cùng lúc hai CTĐT (T02), Đơn xin chuyển hệ đào tạo (T03), Đơn xin chuyển điểm học phần (T04), Đơn xin bảo lưu điểm (T05), Đơn xin cấp bản sao từ sổ gốc (T06), Đơn xin chuyển điểm ngoại ngữ (T07), Đơn xin học môn thay thế (T08), Đơn xin miễn thi (T09) và Bảng điểm sinh viên xuất từ cổng đào tạo (T10)."
    )
    _add_body(
        doc,
        "Hiện nay, quy trình tiếp nhận chủ yếu vẫn dựa vào thao tác thủ công: chuyên viên đọc văn bản giấy hoặc ảnh chụp, nhập liệu từng trường thông tin và kiểm tra quy chế bằng mắt thường. Phương thức này tồn tại ba nút thắt lớn:"
    )
    _add_bullet(
        doc,
        "Hao phí công sức nhập liệu lặp lại: ",
        "Mỗi hồ sơ chứa từ 8 đến hơn 90 ô dữ liệu (đặc biệt với bảng điểm nhiều học kỳ). Trong thực nghiệm đo bấm giờ của nhóm, chuyên viên mất trung bình ~103–106 giây/hồ sơ chỉ riêng cho khâu nhập liệu và kiểm tra sơ bộ, dễ quá tải cục bộ vào các đợt xét điểm, xét tốt nghiệp."
    )
    _add_bullet(
        doc,
        "Khoảng cách miền từ nhiễu hình ảnh thực tế: ",
        "Hồ sơ do sinh viên chụp bằng điện thoại di động thường bị nghiêng phối cảnh, bóng đổ, cong mép giấy hoặc ghép nhiều trang ảnh, làm các hệ thống OCR thông thường và mô hình huấn luyện trên bản số sạch suy giảm nghiêm trọng."
    )
    _add_bullet(
        doc,
        "Nguy cơ bỏ sót vi phạm do yếu tố chủ quan: ",
        "Các ràng buộc quy chế tín chỉ (định dạng MSSV 8 chữ số, SĐT 10 số, quy đổi điểm hệ 10 ↔ hệ 4 ↔ điểm chữ, danh mục mã môn CTĐT, số lượng chữ ký/mộc đỏ theo từng biểu mẫu và mốc tên trường lịch sử 01/01/2026) rất dễ bị mắt người bỏ sót khi xử lý liên tục. Thực tế thực nghiệm của đề tài ghi nhận con người đã bỏ sót lỗi MSSV chỉ có 7 chữ số (FTEST_021) ở 2/2 lượt nhập tay thủ công."
    )

    _add_h2(doc, "2. Mục tiêu nghiên cứu")
    _add_body(
        doc,
        "Xây dựng, tối ưu hóa và kiểm chứng định lượng hệ thống HCMUTE DocAI kết hợp học sâu (YOLOv11n + VietOCR), thị giác máy tính cổ điển (OpenCV) và Động cơ quy chế học vụ tất định nhằm nhận dạng, trích xuất cấu trúc và thẩm định tính hợp lệ trên toàn bộ 10 nhóm biểu mẫu học vụ HCMUTE (T01–T10).",
        bold_prefix="Mục tiêu tổng quát: ",
    )
    _add_body(doc, "Các mục tiêu cụ thể bao gồm:")
    _add_bullet(doc, "1. Xây dựng bộ dữ liệu đa miền và kiểm soát chống rò rỉ: ", "Chuẩn hóa tập dữ liệu tổng hợp, ảnh chụp camera thực tế (ẩn danh PII), tập crop dòng tiếng Việt và bộ kiểm thử mù 3 tầng độc lập (BTEST_001–030 chạy đúng 1 lần trên mã nguồn đóng băng).")
    _add_bullet(doc, "2. Huấn luyện thích nghi miền YOLOv11n: ", "Khắc phục Domain Shift từ ảnh scan sạch sang ảnh chụp camera thực tế, kết hợp thuật toán căn đường kẻ dọc bảng điểm OpenCV cho các bảng nhiều cột.")
    _add_bullet(doc, "3. Tinh chỉnh VietOCR chuyên miền học vụ: ", "Fine-tune kiến trúc VGG19-BN + Transformer nhằm tăng tỷ lệ khớp đúng tuyệt đối (Exact Match) và giảm CER trên từ vựng, mã học phần và điểm số HCMUTE.")
    _add_bullet(doc, "4. Thiết kế Academic Rule Engine tất định: ", "Xây dựng 5 nhóm luật (R1x–R5x) và kiểm chứng độc lập trên 60 ca biên đạt FAR = 0.00%, FRR = 0.00%.")
    _add_bullet(doc, "5. Đánh giá thực tiễn HITL và tối ưu hóa triển khai: ", "Đo kiểm công bằng 90 lượt bấm giờ HITL thật, hoàn thiện ứng dụng Web Streamlit đóng gói 1-click kèm ONNX Runtime phục vụ máy tính văn phòng không GPU.")

    _add_h2(doc, "3. Câu hỏi nghiên cứu (Research Questions)")
    _add_bullet(doc, "RQ1 (Fine-tuning VietOCR): ", "Việc tinh chỉnh mô hình Seq2Seq VietOCR (VGG19-BN + Transformer) trên dữ liệu dòng chữ biểu mẫu HCMUTE cải thiện Exact Match, CER và WER như thế nào so với mô hình tiền huấn luyện gốc?")
    _add_bullet(doc, "RQ2 (Domain Adaptation YOLOv11n): ", "Chiến lược huấn luyện thích nghi miền 2 giai đoạn giúp YOLOv11n cải thiện mAP@0.5, Precision và Recall ra sao khi chuyển từ miền tài liệu số sang ảnh chụp camera thực tế?")
    _add_bullet(doc, "RQ3 (Kiểm thử mù 3 tầng và khoảng cách miền): ", "Hệ thống tổng quát hóa như thế nào trên bộ kiểm thử mù hoàn toàn mới (tài liệu số, bản mô phỏng quét nhẹ) so với tập stress-test ảnh chụp camera cầm tay, từ đó xác định phạm vi triển khai chuẩn nào?")
    _add_bullet(doc, "RQ4 (An toàn quy chế và hiệu quả HITL thực tế): ", "Rule Engine tất định kiểm soát rủi ro lọt vi phạm (FAR) như thế nào trên 60 ca biên, và thực nghiệm bấm giờ đối chứng chéo 90 lượt (N = 3) cho thấy AI + HITL tiết kiệm bao nhiêu công sức thực tế so với quy trình thủ công?")
    _add_bullet(doc, "RQ5 (Tối ưu hóa triển khai ONNX Runtime): ", "Chuyển đổi YOLOv11n sang ONNX Runtime tăng tốc độ suy luận trên CPU/GPU và bảo toàn độ trung thực hộp biên như thế nào trong bức tranh độ trễ toàn quy trình (End-to-End)?")

    _add_h2(doc, "4. Quy chuẩn đạo đức và bảo mật dữ liệu cá nhân")
    _add_body(
        doc,
        "Nhóm nghiên cứu tuân thủ nghiêm ngặt Nghị định số 13/2023/NĐ-CP về Bảo vệ Dữ liệu Cá nhân trong toàn bộ vòng đời dữ liệu:"
    )
    _add_bullet(doc, "Đồng thuận và mục đích thuần túy học thuật: ", "Mọi tài liệu mẫu thu thập đều phục vụ mục đích nghiên cứu, không sử dụng cho mục đích thương mại.")
    _add_bullet(doc, "Ẩn danh hóa 100% thông tin nhạy cảm (PII): ", "Dữ liệu trong bộ kiểm thử và minh họa sử dụng thông tin sinh viên tổng hợp (MSSV, họ tên, SĐT giả lập) hoặc đã che mờ CCCD, địa chỉ cư trú và thông tin riêng tư.")
    _add_bullet(doc, "Làm sạch siêu dữ liệu (Metadata Scrubbing) và lưu trữ cục bộ: ", "Xử lý chuẩn hóa hướng ảnh EXIF, loại bỏ tọa độ GPS/nhãn thiết bị và vận hành suy luận 100% cục bộ (offline on-premise), không gửi hồ sơ sinh viên lên máy chủ đám mây bên thứ ba."
    )

    # =========================================================================
    # CHƯƠNG 1: CƠ SỞ LÝ LUẬN
    # =========================================================================
    _add_h1(doc, "CHƯƠNG 1: CƠ SỞ LÝ LUẬN VỀ DOCUMENT AI VÀ CÁC CÔNG NGHỆ CỐT LÕI", page_break=True)

    _add_h2(doc, "1.1. Tổng quan về Document AI và xử lý tài liệu thông minh (IDP)")
    _add_body(
        doc,
        "Document AI (Trí tuệ nhân tạo cho tài liệu), hay Xử lý tài liệu thông minh (Intelligent Document Processing – IDP), kết hợp Thị giác máy tính (Computer Vision), Xử lý ngôn ngữ tự nhiên (NLP) và tri thức nghiệp vụ miền. "
        "Khác với OCR cổ điển chỉ xuất ra văn bản phẳng không có ngữ nghĩa, Document AI hướng đến hiểu cấu trúc thị giác tài liệu (Visual Document Understanding – VDU): phân loại biểu mẫu, định vị phân cấp bố cục, bóc tách cặp khóa–giá trị (Key–Value Pairs), khôi phục cấu trúc bảng đa cột (Table Structure Recognition) và thẩm định ràng buộc logic trên dữ liệu có cấu trúc."
    )

    _add_h2(doc, "1.2. Phân biệt đối soát CSDL và kiểm tra tính hợp lệ, nhất quán nội bộ")
    _add_body(doc, "Trong phạm vi nghiên cứu, hệ thống phân định rõ hai lớp kiểm chứng nghiệp vụ:")
    _add_bullet(doc, "1. Đối soát cơ sở dữ liệu quản lý đào tạo (ERP/SIS): ", "Truy vấn trực tiếp máy chủ dữ liệu của Nhà trường (qua SQL/API) để xác minh tình trạng học phí, lịch sử học tập thực tế của sinh viên. Lớp này thuộc hạ tầng tích hợp nội bộ của Nhà trường ở giai đoạn vận hành chính thức.")
    _add_bullet(doc, "2. Kiểm tra tính hợp lệ và nhất quán nội bộ (trọng tâm đề tài): ", "Hệ thống đóng vai trò trợ lý thẩm định tiền kiểm, tự động xác minh bản thân văn bản sinh viên nộp có hợp chuẩn, đầy đủ thành phần pháp lý và nhất quán logic nội tại hay không trước khi cán bộ phê duyệt.")
    _add_body(doc, "Các nhóm ràng buộc nội hàm cốt lõi do Academic Rule Engine đảm nhiệm gồm:")
    _add_bullet(doc, "Nhóm R1x (Định danh sinh viên & tên trường): ", "Kiểm tra MSSV đủ 8 chữ số bắt đầu bằng chữ số ‘2’ (R10), nhất quán MSSV trên cùng văn bản (R13), quy chuẩn họ tên (R15), khớp khóa của mã lớp (R16), định dạng email và đối chiếu MSSV (R17–R18), số điện thoại 10 số (R1A), và chuẩn hóa tên trường lịch sử theo mốc thời gian (R1B).")
    _add_bullet(doc, "Nhóm R2x (Thời gian và niên đại): ", "Kiểm tra tính hợp lệ lịch (R22), không cho phép ngày lập đơn ở tương lai (R23), không trước năm nhập học (R24), năm học liên tiếp hợp lệ (R25) và học kỳ trong {HK1, HK2, HK3/Hè} (R27).")
    _add_bullet(doc, "Nhóm R3x (Tính đầy đủ pháp lý theo loại đơn T01–T10): ", "Kiểm tra đủ trường bắt buộc của từng biểu mẫu (R30–R31), số lượng dấu hiệu chữ ký tối thiểu (R32, ví dụ T01 yêu cầu 5 chữ ký, T08 yêu cầu 3 chữ ký) và số lượng dấu hiệu mộc đỏ (R33).")
    _add_bullet(doc, "Nhóm R4x (Học phần và điểm số): ", "Kiểm tra định dạng mã học phần (R40), đối chiếu danh mục CTĐT (R41, R43, R45), phát hiện môn lặp (R42), số tín chỉ nguyên trong [1, 15] (R44), điểm hệ 10 trong [0.0, 10.0] (R46), điểm chữ hợp lệ (R48) và quy đổi chặt chẽ thang 10 ↔ thang 4 ↔ điểm chữ (R49, R4A).")
    _add_bullet(doc, "Nhóm R5x (Cảnh báo độ tin cậy OCR): ", "Tự động kích hoạt cảnh báo WARNING chuyển hậu kiểm thủ công khi bất kỳ trường trọng yếu nào có độ tin cậy OCR dưới ngưỡng 75% (R50).")

    _add_h2(doc, "1.3. Phát hiện vùng bố cục với kiến trúc YOLOv11")
    _add_body(
        doc,
        "YOLOv11 (Ultralytics, 2024) là kiến trúc phát hiện đối tượng một giai đoạn gọn nhẹ, phù hợp triển khai cục bộ trên máy văn phòng. So với thế hệ trước, YOLOv11 tích hợp khối trích xuất đặc trưng C3k2 và mô-đun chú ý không gian C2PSA (Cross Stage Partial with Pointwise Spatial Attention), cải thiện khả năng định vị các vùng chữ nhỏ và dải hẹp của biểu mẫu hành chính. "
        "Đầu phát hiện không neo (Anchor-free Detection Head) sử dụng hàm mất mát CIoU kết hợp DFL (Distribution Focal Loss) giúp định vị hộp biên linh hoạt ngay cả khi văn bản bị dịch lề hoặc xoay nhẹ, khắc phục hạn chế cứng nhắc của phương pháp khớp tọa độ cố định (Template Matching)."
    )

    _add_h2(doc, "1.4. Nhận dạng ký tự quang học tiếng Việt với VietOCR (VGG19-BN + Transformer)")
    _add_body(
        doc,
        "Tiếng Việt có hệ thống dấu thanh (huyền, sắc, hỏi, ngã, nặng) và nguyên âm ghép phức tạp, khiến các bộ OCR tổng quát đa ngôn ngữ thường nhầm dấu khi gặp ảnh mờ hoặc nét in mảnh. "
        "VietOCR kết hợp mạng tích chập VGG19-BN (trích xuất bản đồ đặc trưng thị giác bền vững với biến thiên tương phản nhờ chuẩn hóa BatchNorm) với bộ mã hóa–giải mã Transformer (Multi-Head Attention) nhằm học đồng thời hình dạng ký tự và ngữ cảnh chuỗi tiếng Việt. "
        "Hiệu năng OCR được đánh giá định lượng qua ba chỉ số chuẩn: Tỷ lệ lỗi ký tự (CER – Character Error Rate), Tỷ lệ lỗi từ (WER – Word Error Rate) và Tỷ lệ khớp đúng tuyệt đối (Exact Match – EM, chỉ tiêu khắt khe nhất đối với MSSV, mã học phần và điểm số)."
    )

    _add_h2(doc, "1.5. Cơ chế cộng tác con người (Human-in-the-Loop – HITL)")
    _add_body(
        doc,
        "Trong nghiệp vụ hành chính giáo dục, tự động hóa “hộp đen” 100% không có người kiểm duyệt là không đảm bảo trách nhiệm pháp lý. "
        "Kiến trúc Human-in-the-Loop (HITL) phân công vai trò tối ưu: tầng AI đảm nhận trích xuất hàng loạt trường dữ liệu và chạy đối soát quy chế tự động không mỏi mắt, sau đó trình bày trực quan các cảnh báo màu vàng (WARNING) hoặc đỏ (INVALID) để chuyên viên tập trung rà soát, chỉ chỉnh sửa các ô ngoại lệ rồi xác nhận. "
        "Cách tiếp cận này vừa cắt giảm mạnh khối lượng gõ phím lặp lại, vừa ngăn chặn rủi ro lọt hồ sơ sai quy chế."
    )

    _add_h2(doc, "1.6. Nguyên tắc xử lý tên gọi lịch sử của Nhà trường theo mốc pháp lý")
    _add_callout(
        doc,
        "NGUYÊN TẮC LƯU TRỮ KÉP VÀ PHÂN BIỆT HAI MỐC THỜI GIAN VĂN BẢN",
        "Hệ thống áp dụng nguyên tắc lưu trữ kép (Dual Representation): giữ nguyên văn chuỗi tên trường trích xuất từ văn bản gốc (Raw extracted text), đồng thời ánh xạ nội bộ về mã thực thể thống nhất (Canonical entity: HCMUTE). "
        "Luật R1B phân biệt rõ hai mốc thời gian trong quy chế: (1) ngày 15/05/2020 (ký hiệu NHL15052020 trên phôi ISO 9001:2015 của Phòng Đào tạo) là ngày hiệu lực ban hành phôi biểu mẫu; "
        "(2) ngày 01/01/2026 là mốc chuyển tiếp tên gọi chính thức trong kịch bản dữ liệu HKI 2026–2027 (từ 'Trường Đại học Sư phạm Kỹ thuật TP. Hồ Chí Minh' sang 'Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh'). "
        "Hồ sơ mang tên lịch sử lập trước 01/01/2026 được chấp nhận hợp lệ; hồ sơ lập sau mốc chuyển đổi hoặc khuyết ngày lập đơn sẽ tự động bật cờ WARNING chuyển kiểm tra thủ công."
    )

    # =========================================================================
    # CHƯƠNG 2: DỮ LIỆU, PHƯƠNG PHÁP & XÂY DỰNG PIPELINE
    # =========================================================================
    _add_h1(doc, "CHƯƠNG 2: THIẾT KẾ BỘ DỮ LIỆU, CHỐNG RÒ RỈ VÀ XÂY DỰNG PIPELINE", page_break=True)

    _add_h2(doc, "2.1. Bộ dữ liệu huấn luyện và chiến lược chống rò rỉ dữ liệu 3 tầng")
    _add_body(doc, "Nhóm xây dựng hệ sinh thái dữ liệu phân tầng nghiêm ngặt theo nguyên tắc chia ở cấp độ tài liệu (Document-level Split, 0 trùng lặp mã băm SHA-256) cho từng tác vụ học sâu và tách biệt hoàn toàn tập đánh giá cuối:")
    _add_bullet(
        doc,
        "Tập huấn luyện phát hiện bố cục (YOLOv11n): ",
        "Gồm 500 ảnh biểu mẫu tổng hợp đa dạng 10 loại đơn T01–T10 (Synthetic Stage 2, huấn luyện nền) và 120 ảnh chụp smartphone thực tế (Domain Adaptation Dataset, chia độc lập 85 Train / 18 Validation / 17 Test camera độc lập — Zero Data Leakage) được gán nhãn 18 lớp đối tượng học vụ."
    )
    _add_bullet(
        doc,
        "Tập huấn luyện nhận dạng văn bản (VietOCR): ",
        "Trích xuất 4.520 ảnh crop dòng và ô chữ tiếng Việt chuyên miền HCMUTE (họ tên, MSSV, tên học phần, mã môn, điểm số, ngày tháng), chia độc lập 3.653 mẫu Train và 867 mẫu Test đối chứng."
    )
    _add_bullet(
        doc,
        "Bộ đánh giá đầu-cuối 3 tầng chống rò rỉ (Tuần 7–8): ",
        "Trong quá trình nâng cấp thuật toán căn cột bảng điểm OpenCV, nhóm phát hiện việc mở kiểm tra lỗi trên 30 tờ giấy thực địa (FTEST_001–030) sẽ làm mất tính “mù tuyệt đối” nếu tiếp tục gọi bộ này là blind test. Để bảo đảm kỷ luật khoa học, nhóm tái phân loại FTEST_001–030 thành Tầng 3 (Tập Stress-test & Phân tích lỗi thực địa), đồng thời đóng băng 100% mã nguồn suy luận và sinh mới hoàn toàn bộ Strictly Blind Hold-Out v2 (BTEST_001–030, seed 20261123, loại trừ 100% 140 MSSV, 128 họ tên và 117 SĐT từng xuất hiện ở mọi tập trước đó) rồi chạy đúng một lần duy nhất trên hai điều kiện: Tầng 1 (frozen_clean — tài liệu số sạch, N = 30) và Tầng 2 (frozen_simscan — mô phỏng quét nhẹ xoay ±1.2°, mờ nhẹ, nhiễu hạt giấy, nén JPEG Q82, N = 30)."
    )

    _add_h2(doc, "2.2. Kiến trúc pipeline 5 tầng toàn trình")
    _add_body(doc, "Hệ thống HCMUTE DocAI vận hành theo luồng 5 tầng tuần tự có kiểm soát sai số:")
    _add_bullet(
        doc,
        "Tầng 1 — Tiền xử lý tài liệu kiểu CamScanner (document_scanner.py): ",
        "Tự động đọc cờ EXIF để xoay đúng chiều ảnh chụp, dò đường bao 4 góc trang giấy lớn nhất, áp dụng phép biến đổi phối cảnh 4 điểm (Perspective Transform) và cân bằng nền khử bóng đổ cục bộ (Magic Color) sao cho chữ in sắc nét nhưng vẫn bảo toàn nguyên vẹn kênh màu đỏ của con dấu và nét mực xanh của chữ ký."
    )
    _add_bullet(
        doc,
        "Tầng 2 — Phát hiện bố cục và xác thực dấu hiệu chữ ký/mộc (YOLOv11n + HSV): ",
        "YOLOv11n Domain-Adapted (chạy được trên cả PyTorch .pt và ONNX .onnx) phát hiện 18 lớp trường thông tin và phân loại 10 mẫu biểu mẫu (T01–T10). Riêng xác thực pháp lý chân trang được định danh chuẩn xác là phát hiện dấu hiệu có/không có nét mực chữ ký (Signature Presence) và dấu hiệu con dấu mộc đỏ (kết hợp phân ngưỡng không gian màu HSV với lọc hình học mộc tròn), chưa bao gồm nhận dạng sinh trắc học định danh người ký."
    )
    _add_bullet(
        doc,
        "Tầng 3 — Nhận dạng chữ VietOCR và thuật toán căn cột bảng điểm OpenCV (inference_engine.py): ",
        "Các vùng crop trường thông tin được nhận dạng bởi VietOCR Fine-tuned kèm cắt dòng ngang đơn (Single-line Horizontal Slicing) cho khối đa dòng. Đối với bảng điểm (T10) khi in ra khổ A4, cột tên học phần bị co hẹp và xuống nhiều dòng khiến chia tỷ lệ cột cố định gây lệch cột tín chỉ sang cột điểm số. Nhóm thiết kế thuật toán _detect_transcript_vertical_gridlines sử dụng bộ lọc đạo hàm ngang Sobel X, giãn ngang (3, 1), mở hình thái dọc MORPH_OPEN và làm mịn Gaussian (9, 1) trên trang đầu kết hợp bắt khớp tỷ lệ 11 đường chia dọc của 10 cột bảng điểm cùng ngưỡng hóa Otsu cho dải tiêu đề học kỳ tối màu, giúp tách chính xác từng ô cột mà không làm suy giảm độ chính xác trên bảng điểm xuất trực tiếp từ cổng sinh viên."
    )
    _add_bullet(
        doc,
        "Tầng 4 — Động cơ quy chế học vụ tất định (rule_engine.py): ",
        "Tiếp nhận cấu trúc JSON chuẩn hóa từ Tầng 3, đối soát đồng thời 5 nhóm luật R1x–R5x (hơn 25 mã luật chi tiết) để kết luận trạng thái tổng (VALID / WARNING / INVALID), điểm tuân thủ (%) và cờ kích hoạt hậu kiểm (needs_manual_review)."
    )
    _add_bullet(
        doc,
        "Tầng 5 — Ứng dụng Web Streamlit, hậu kiểm HITL và công cụ đo bấm giờ (app.py & hitl_timer_app.py): ",
        "Cung cấp giao diện 4 tab trực quan cho phép tải ảnh/PDF, bật/tắt Auto Document Scanner, chuyển đổi PyTorch/ONNX, chỉnh sửa trực tiếp các trường/dòng môn học với tái thẩm định tức thì và xuất báo cáo JSON/CSV. Bên cạnh đó, nhóm phát triển công cụ bấm giờ độc lập hitl_timer_app.py để ghi nhận tự động log thời gian 5 giai đoạn cho thực nghiệm HITL 90 lượt."
    )

    _add_h2(doc, "2.3. Chiến lược huấn luyện học sâu và tối ưu hóa ONNX Runtime")
    _add_body(doc, "Hai mô hình học sâu lõi được huấn luyện bài bản trên nền tảng Kaggle GPU NVIDIA Tesla T4 với các siêu tham số được kiểm soát chặt chẽ:")
    _add_bullet(
        doc,
        "Huấn luyện YOLOv11n 2 giai đoạn: ",
        "Giai đoạn 1 (train_yolov11_vietocr_kaggle.ipynb) huấn luyện nền từ yolo11n.pt (đối chứng với yolov8n) trong 50 epochs, imgsz = 1024, batch = 16, tối ưu AdamW (lr0 = 0.001), patience = 12. Giai đoạn 2 — Thích nghi miền thực tế (train_yolov11_domain_adaptation_kaggle.ipynb) nâng độ phân giải lên imgsz = 1280 để giữ chi tiết ô bảng nhỏ, huấn luyện 50 epochs (patience = 15, batch = 8), AdamW với tốc độ học nhỏ hơn (lr0 = 0.0008, lrf = 0.01, weight_decay = 0.0005), kèm tăng cường dữ liệu chuyên biệt cho tài liệu (giới hạn góc xoay degrees = 4.0°, giảm mosaic = 0.3 để tránh cắt vỡ cấu trúc hàng/cột)."
    )
    _add_bullet(
        doc,
        "Tinh chỉnh VietOCR (VGG19-BN + Transformer): ",
        "Khởi tạo từ trọng số vgg_transformer tiền huấn luyện (train_vietocr_finetune_kaggle.ipynb), fine-tune 12.000 iterations (~28 epochs), batch_size = 32, lịch trình tốc độ học OneCycleLR (max_lr = 1e-4, pct_start = 0.1). Quá trình huấn luyện hội tụ ổn định: train loss giảm từ 1.274 xuống 0.500; checkpoint tốt nhất đạt valid loss = 0.630 (acc_full_seq = 85.53%, acc_per_char = 87.34%)."
    )
    _add_bullet(
        doc,
        "Xuất mô hình ONNX Runtime: ",
        "Trọng số YOLOv11n tốt nhất (5.27 MB) được chuyển đổi sang định dạng mở ONNX (9.95 MB) tối ưu đồ thị tĩnh nhằm hỗ trợ máy tính văn phòng chỉ có CPU chạy ổn định và độc lập, đồng thời kiểm chứng độ trung thực hộp biên giữa hai backend PyTorch và ONNX."
    )

    # =========================================================================
    # CHƯƠNG 3: THỰC NGHIỆM, ĐÁNH GIÁ KẾT QUẢ VÀ THẢO LUẬN
    # =========================================================================
    _add_h1(doc, "CHƯƠNG 3: THỰC NGHIỆM, ĐÁNH GIÁ KẾT QUẢ VÀ THẢO LUẬN", page_break=True)

    _add_h2(doc, "3.1. Môi trường thực nghiệm và kỷ luật đánh giá")
    _add_body(doc, "Các mô hình học sâu được huấn luyện trên Kaggle GPU NVIDIA Tesla T4 (16 GB VRAM). Toàn bộ thực nghiệm đánh giá đầu-cuối, benchmark phần cứng và thực nghiệm bấm giờ HITL 90 lượt được thực thi cục bộ trên cấu hình máy tính thực tế:")
    _add_bullet(doc, "Bộ vi xử lý (CPU): ", "Intel Core i5-12500H (12 nhân, 16 luồng), 15.7 GB RAM khả dụng (16 GB DDR4).")
    _add_bullet(doc, "Card đồ họa (GPU): ", "NVIDIA GeForce RTX 3050 Ti Laptop GPU (4 GB VRAM GDDR6).")
    _add_bullet(doc, "Môi trường phần mềm: ", "Windows 11, Python 3.11, PyTorch + CUDA 12.1, Ultralytics YOLOv11, ONNX Runtime, VietOCR, OpenCV và Streamlit.")

    # --- 3.2 RQ1 ---
    _add_h2(doc, "3.2. Kết quả giải quyết RQ1: Tinh chỉnh mô hình VietOCR")
    _add_body(
        doc,
        "Đánh giá độc lập giữa mô hình VietOCR tiền huấn luyện gốc (vgg_transformer) và mô hình sau khi fine-tune chuyên miền HCMUTE (vietocr_hcmute_finetuned.pth) trên 867 mẫu crop văn bản học vụ độc lập được tổng hợp tại Bảng 3.1 và minh họa trực quan ở Hình 3.1."
    )
    _add_table_caption(doc, "Bảng 3.1: So sánh hiệu năng VietOCR Baseline và Fine-tuned trên 867 mẫu kiểm thử độc lập (RQ1)")
    _add_styled_table(
        doc,
        ["Chỉ số đánh giá", "VietOCR Baseline (gốc)", "VietOCR Fine-tuned (HCMUTE)", "Chênh lệch (Δ)"],
        [
            ["Tỷ lệ khớp đúng tuyệt đối — Exact Match (%)", "51.67%", "69.78%", "+18.11%"],
            ["Số mẫu đúng tuyệt đối trên 867 mẫu", "448 / 867", "605 / 867", "+157 mẫu"],
            ["Tỷ lệ lỗi ký tự — CER (%) [càng thấp càng tốt]", "50.62%", "42.98%", "-7.64%"],
            ["Tỷ lệ lỗi từ — WER (%) [càng thấp càng tốt]", "47.46%", "48.10%", "+0.64%"],
        ],
        col_widths_cm=[6.5, 3.0, 3.4, 2.6],
        font_size=10.5,
        center_cols=[1, 2, 3],
    )
    _add_figure(doc, IMG_VIETOCR, "Hình 3.1: Biểu đồ so sánh Exact Match, CER và WER của VietOCR trước và sau fine-tuning trên 867 mẫu test (RQ1)", width_cm=15.2)
    _add_body(
        doc,
        "Phân tích kết quả RQ1: Mô hình VietOCR sau tinh chỉnh tăng vọt +18.11% ở chỉ tiêu khắt khe nhất là Exact Match (từ 448 lên 605/867 mẫu khớp đúng từng ký tự), đồng thời giảm tỷ lệ lỗi ký tự CER -7.64% (từ 50.62% xuống 42.98%). "
        "Đáng chú ý, chỉ số WER tăng nhẹ +0.64% (từ 47.46% lên 48.10%) dù CER giảm mạnh; phân tích lỗi cho thấy trên một số ảnh crop dòng dài hoặc nhiễu nặng có nhiều từ dính nhau, sự thay đổi vị trí khoảng trắng làm tăng số từ lệch theo phép đo WER dù số ký tự đúng tăng lên. Trong nghiệp vụ học vụ, bước nhảy +18.11% Exact Match có ý nghĩa thực tiễn lớn nhất vì các trường khóa (MSSV, mã môn, điểm số, SĐT) đòi hỏi đúng tuyệt đối 100%."
    )

    # --- 3.3 RQ2 ---
    _add_h2(doc, "3.3. Kết quả giải quyết RQ2: Thích nghi miền YOLOv11n")
    _add_body(
        doc,
        "Để đánh giá năng lực khắc phục suy giảm miền (Domain Shift) khi chuyển từ dữ liệu tổng hợp sang ảnh chụp điện thoại thực tế, nhóm đo lường trực tiếp trên tập kiểm thử camera độc lập N = 17 (Zero Data Leakage). Kết quả chi tiết thể hiện tại Bảng 3.2, Hình 3.2 và đường cong huấn luyện 50 epochs tại Hình 3.3."
    )
    _add_table_caption(doc, "Bảng 3.2: Hiệu năng phát hiện bố cục YOLOv11n trước và sau thích nghi miền trên tập camera độc lập N = 17 (RQ2)")
    _add_styled_table(
        doc,
        ["Chỉ số đánh giá (N = 17 camera test)", "Baseline (Zero-shot)", "Domain-Adapted (v2)", "Chênh lệch (Δ)", "Hệ số tăng"],
        [
            ["Precision (Độ chính xác)", "29.19%", "40.48%", "+11.29%", "1.39×"],
            ["Recall (Độ bao phủ)", "14.89%", "34.11%", "+19.22%", "2.29×"],
            ["mAP@0.5 (Độ chuẩn nhận diện)", "10.53%", "34.72%", "+24.19%", "3.30×"],
            ["mAP@0.5:0.95 (Chặt chẽ đa ngưỡng IoU)", "2.66%", "12.22%", "+9.56%", "4.59×"],
        ],
        col_widths_cm=[5.6, 2.7, 2.9, 2.3, 2.0],
        font_size=10.5,
        center_cols=[1, 2, 3, 4],
    )
    _add_figure(doc, IMG_DA, "Hình 3.2: So sánh Precision, Recall, mAP@0.5 và mAP@0.5:0.95 của YOLOv11n trước và sau Domain Adaptation (RQ2)", width_cm=13.5)
    _add_figure(doc, IMG_CURVES, "Hình 3.3: Đường cong hội tụ hàm mất mát (box/cls/dfl) và mAP qua 50 epochs huấn luyện thích nghi miền YOLOv11n", width_cm=15.0)
    _add_callout(
        doc,
        "PHÂN TÍCH PHƯƠNG PHÁP LUẬN VỀ CHỈ SỐ mAP VÀ BỔ TRỢ CĂN LƯỚI OPENCV",
        "Lưu ý rằng ở giai đoạn khảo sát sơ bộ trên toàn bộ 120 ảnh camera thô, YOLOv11n zero-shot chỉ đạt mAP@0.5 = 6.89%; khi đánh giá nghiêm ngặt trên tập kiểm thử tách độc lập N = 17 (Zero Data Leakage), Baseline đạt 10.53% và tăng lên 34.72% (+24.19%, gấp 3.30 lần) sau Domain Adaptation. "
        "Phân tích theo từng lớp (domain_adaptation_per_class.csv) cho thấy các trường định danh cốt lõi đạt mAP@0.5 khá cao: faculty (65.9%), dob (63.8%), major (63.7%), student_name (59.4%), student_id (48.2%), phone (46.7%), date (44.1%) và stamp (37.9%). "
        "Ngược lại, các ô bảng kích thước cực nhỏ có tỷ lệ điểm ảnh thấp như credits (1.7%), score (3.4%) và course_code (12.5%) kéo trung bình mAP 18 lớp xuống. Đây chính là lý do khoa học để hệ thống kết hợp YOLOv11n với thuật toán căn đường kẻ dọc OpenCV và Table Grid Fallback ở Tầng 3 nhằm khôi phục toàn bộ bảng môn học thay vì chỉ dựa vào bounding box YOLO đơn lẻ."
    )

    # --- 3.4 RQ3 (3-Tier Blind Test + cv2 Gridlines) ---
    _add_h2(doc, "3.4. Kết quả giải quyết RQ3: Kiểm thử mù đầu-cuối 3 tầng và căn cột bảng điểm OpenCV")
    _add_body(
        doc,
        "Để đánh giá khách quan khả năng tổng quát hóa đầu-cuối của toàn bộ pipeline sau khi đóng băng mã nguồn, nhóm thực hiện đánh giá đồng bộ trên 3 tầng dữ liệu độc lập (mỗi tầng N = 30 hồ sơ phủ đều cả 10 loại biểu mẫu T01–T10, mỗi loại 3 hồ sơ, trong đó gài sẵn 2 ca vi phạm thật gồm 1 ca SĐT 8 chữ số ở T04 và 1 ca MSSV 7 chữ số ở T07). "
        "Đặc biệt, Tầng 1 (frozen_clean) và Tầng 2 (frozen_simscan) sử dụng bộ hồ sơ mù hoàn toàn mới BTEST_001–030 (seed 20261123) và được chạy đúng một lần duy nhất trên mã nguồn đóng băng. Kết quả tổng hợp và chi tiết từng trường được trình bày tại Bảng 3.3, Bảng 3.4, Hình 3.4 và Hình 3.5."
    )
    _add_table_caption(doc, "Bảng 3.3: Tổng hợp kết quả đánh giá đầu-cuối trên 3 tầng dữ liệu độc lập (N = 30 hồ sơ/tầng, trước HITL)")
    _add_styled_table(
        doc,
        ["Tầng đánh giá (N = 30)", "Kỷ luật dữ liệu", "Thẩm định đúng (pre-HITL)", "Chính xác cấp trường", "FAR (lọt lỗi)", "FRR (cảnh báo dư)"],
        [
            ["Tầng 1: Tài liệu số sạch (frozen_clean)", "Mù hoàn toàn (BTEST, chạy 1 lần)", "20 / 30 (66.67%)", "529 / 704 (75.14%)", "1 / 2 (50.00%)*", "9 / 28 (32.14%)"],
            ["Tầng 2: Mô phỏng quét nhẹ (frozen_simscan)", "Mù hoàn toàn (BTEST, chạy 1 lần)", "18 / 30 (60.00%)", "520 / 704 (73.86%)", "1 / 2 (50.00%)*", "11 / 28 (39.29%)"],
            ["Tầng 3a: Ảnh chụp camera thô (real_raw)", "Thực địa giấy thật (FTEST, không scan)", "2 / 30 (6.67%)", "126 / 721 (17.48%)", "0 / 2 (0.00%)", "28 / 28 (100.0%)"],
            ["Tầng 3b: Camera + Auto Scanner (real_scanned)", "Thực địa giấy thật (FTEST, có scan)", "8 / 30 (26.67%)", "376 / 721 (52.15%)", "0 / 2 (0.00%)", "22 / 28 (78.57%)"],
        ],
        col_widths_cm=[4.2, 3.2, 2.3, 2.3, 1.8, 1.7],
        font_size=9.5,
        center_cols=[2, 3, 4, 5],
    )
    _add_body(
        doc,
        "*Ghi chú về ca FAR duy nhất trên tập mù BTEST: Trong 2 ca gài vi phạm, hệ thống chặn chính xác ca BTEST_020 (MSSV 7 chữ số → INVALID), nhưng bỏ lọt ca BTEST_011 (đơn T04 gài SĐT 8 chữ số '09165421') do tầng OCR bỏ trống trường SĐT nên luật R1A không có chuỗi đầu vào để kích hoạt. Nhóm giữ nguyên kết quả 1 lần chạy theo đúng kỷ luật đóng băng để bảo toàn tính khách quan khoa học.",
        space_after=6,
    )

    _add_table_caption(doc, "Bảng 3.4: Độ chính xác trích xuất chi tiết từng trường trọng yếu (Exact Match) trên 3 tầng đánh giá")
    _add_styled_table(
        doc,
        ["Trường dữ liệu", "Tầng 1: frozen_clean", "Tầng 2: frozen_simscan", "Tầng 3a: real_raw", "Tầng 3b: real_scanned"],
        [
            ["Mã số sinh viên (MSSV)", "25 / 30 (83.33%)", "27 / 30 (90.00%)", "16 / 30 (53.33%)", "22 / 30 (73.33%)"],
            ["Họ và tên sinh viên", "25 / 30 (83.33%)", "22 / 30 (73.33%)", "18 / 30 (60.00%)", "25 / 30 (83.33%)"],
            ["Số điện thoại liên hệ", "23 / 27 (85.19%)", "23 / 27 (85.19%)", "8 / 27 (29.63%)", "16 / 27 (59.26%)"],
            ["Mã học phần", "143 / 201 (71.14%)", "137 / 201 (68.16%)", "35 / 210 (16.67%)", "116 / 210 (55.24%)"],
            ["Điểm số học phần (thang 10)", "112 / 161 (69.57%)", "113 / 161 (70.19%)", "8 / 162 (4.94%)", "47 / 162 (29.01%)"],
            ["Số tín chỉ học phần", "147 / 201 (73.13%)", "144 / 201 (71.64%)", "27 / 208 (12.98%)", "104 / 208 (50.00%)"],
            ["Dấu hiệu nét mực chữ ký (Presence)", "27 / 27 (100.00%)", "27 / 27 (100.00%)", "11 / 27 (40.74%)", "19 / 27 (70.37%)"],
            ["Dấu hiệu con dấu mộc đỏ (Presence)", "27 / 27 (100.00%)", "27 / 27 (100.00%)", "3 / 27 (11.11%)", "27 / 27 (100.00%)"],
            ["Tổng hợp toàn bộ trường (Field-level)", "529 / 704 (75.14%)", "520 / 704 (73.86%)", "126 / 721 (17.48%)", "376 / 721 (52.15%)"],
        ],
        col_widths_cm=[4.7, 2.7, 2.7, 2.7, 2.7],
        font_size=9.5,
        center_cols=[1, 2, 3, 4],
        bold_last_row=True,
    )
    _add_figure(doc, IMG_FIELDS, "Hình 3.4: Độ chính xác trích xuất cấp trường trên 3 tầng đánh giá (frozen_clean, frozen_simscan, real_scanned)", width_cm=15.2)
    _add_figure(doc, IMG_TIERS, "Hình 3.5: Đối chứng tổng quan tỷ lệ thẩm định đúng trước HITL và cấp trường giữa 3 tầng đầu vào", width_cm=12.5)

    _add_body(
        doc,
        "Hiệu quả của tiền xử lý Auto Document Scanner và căn cột bảng điểm OpenCV: Trên cùng 30 ảnh chụp giấy thật (Tầng 3), việc bật bộ tiền xử lý Auto Document Scanner kéo độ chính xác cấp trường tăng gấp 3 lần (từ 17.48% lên 52.15%), tỷ lệ phát hiện mộc đỏ tăng từ 11.11% lên 100.00% (27/27) và phán quyết đúng trước HITL tăng gấp 4 lần (từ 2/30 lên 8/30). "
        "Riêng trên 3 bảng điểm giấy thật được quét từng trang bằng ứng dụng CamScanner rồi ghép dọc (FTEST_028–030), thuật toán _detect_transcript_vertical_gridlines khử hoàn toàn hiện tượng lệch cột tín chỉ sang cột điểm: khớp mã học phần đạt 20/24, 29/30 và 34/35; khớp điểm số trên các môn nhận diện được đạt 19/20 (95.0%), 25/26 (96.2%) và 28/33 (84.8%), đồng thời đảm bảo 0% suy giảm trên bảng điểm xuất từ cổng sinh viên (transcript_sample_046.png: 35/35 môn VALID; NguyenBachTung_Academic_Transcript.jpg: 56 môn).",
        bold_prefix="Phân tích kỹ thuật và phạm vi triển khai chuẩn: ",
    )
    _add_body(
        doc,
        "So sánh Tầng 1 (75.14%) và Tầng 2 (73.86%) cho thấy hệ thống rất bền vững trước nhiễu quét văn phòng thông thường (chỉ giảm -1.28% cấp trường), trong khi ảnh chụp tay cầm trực tiếp (Tầng 3b: 52.15%) chịu khoảng cách miền lớn do bóng đổ mạnh, cong giấy và ghép dọc nhiều trang. "
        "Từ kết quả này, nhóm xác định rõ phạm vi triển khai chuẩn: khuyến nghị quét đơn giấy bằng máy scan/app CamScanner và nộp trực tiếp file PDF/ảnh xuất từ cổng sinh viên đối với bảng điểm."
    )

    # --- 3.5 Rule Engine 60 ca biên + Error Analysis ---
    _add_h2(doc, "3.5. Kiểm thử độc lập 60 ca biên Rule Engine và phân tích bóc tách lỗi")
    _add_body(
        doc,
        "Nhằm tách bạch năng lực suy luận logic của Động cơ quy chế khỏi sai số nhận dạng ở tầng thị giác/OCR, nhóm xây dựng bộ kiểm thử đơn vị gồm 60 kịch bản biên độc lập (pipeline/test_rule_engine_boundary.py) trải đều 9 nhóm tình huống nghiệp vụ khó nhất. Kết quả chi tiết được tổng hợp tại Bảng 3.5."
    )
    _add_table_caption(doc, "Bảng 3.5: Kết quả kiểm thử đơn vị 60 ca biên độc lập của Academic Rule Engine (rule_engine_boundary_test_results.csv)")
    _add_styled_table(
        doc,
        ["Nhóm kịch bản kiểm thử biên", "Số ca", "Khớp kỳ vọng", "Ví dụ ca biên điển hình đã xác minh"],
        [
            ["1. Điểm số biên thang 10–4–chữ", "16", "16 / 16 (100%)", "3.9 (F) vs 4.0 (D), 8.4 (B+) vs 8.5 (A), -0.5, 10.5, lỗi OCR 60.0, môn P"],
            ["2. Mâu thuẫn quy đổi điểm", "3", "3 / 3 (100%)", "8.5 nhưng ghi 3.0 (R49) hoặc chữ B (R4A); điểm chữ Z (R48)"],
            ["3. Khuyết thiếu dữ liệu pháp lý", "7", "7 / 7 (100%)", "Thiếu MSSV/họ tên (R30), thiếu chữ ký (R32), thiếu mộc đỏ (R33), bảng trống (R31)"],
            ["4. Niên đại và mốc thời gian", "6", "6 / 6 (100%)", "Ngày tương lai 30/12/2030 (R23), ngày trước năm tuyển sinh (R24), 31/02/2026 (R22), HK4 (R27)"],
            ["5. Học phần và danh mục CTĐT", "7", "7 / 7 (100%)", "Mã môn lặp (R42), sai định dạng PR23 (R40), lệch tên/tín chỉ CTĐT (R43, R45), TC = 0 hoặc 2.5 (R44)"],
            ["6. Định danh sinh viên", "8", "8 / 8 (100%)", "MSSV bắt đầu bằng 1 hoặc 7 chữ số (R10), 2 MSSV mâu thuẫn (R13), lớp/email lệch MSSV (R16, R18), SĐT 9 số (R1A)"],
            ["7. Tên trường lịch sử (mốc 01/01/2026)", "4", "4 / 4 (100%)", "Tên lịch sử trước mốc (VALID), tên lịch sử khuyết ngày (WARNING), tên trường lạ (WARNING)"],
            ["8. Đặc thù 10 biểu mẫu T01–T10", "6", "6 / 6 (100%)", "T01 thiếu 5 chữ ký, T02 thiếu ngành, T03 thiếu lý do, T06 thiếu văn bằng, T08 thiếu 3 chữ ký, T09 thiếu mộc"],
            ["9. Hồ sơ chuẩn hợp lệ", "3", "3 / 3 (100%)", "T05 bảo lưu chuẩn, T01 đủ 5 chữ ký, T10 bảng điểm chuẩn (VALID, không báo động giả)"],
            ["Tổng cộng (FAR = 0.00%, FRR = 0.00%)", "60", "60 / 60 (100%)", "FAR = 0/42 (0.00%) | FRR = 0/18 (0.00%) | Kích hoạt HITL đúng 42/42 ca bất thường"],
        ],
        col_widths_cm=[4.2, 1.3, 2.5, 7.5],
        font_size=9.5,
        center_cols=[1, 2],
        bold_last_row=True,
    )
    _add_body(
        doc,
        "Phân tích bóc tách nguồn gốc lỗi đầu-cuối (Error Analysis): Trên tập kiểm chứng giai đoạn phát triển (N = 17, validation_accuracy_before_after.csv), 85.71% sai lệch trước HITL (6/7 ca) bắt nguồn từ tầng OCR và 14.29% (1/7 ca) từ lệch ô bảng do góc nghiêng, trong khi lỗi logic của Rule Engine là 0.00% (0/7 ca). "
        "Khi mở rộng sang 30 hồ sơ mù (BTEST) và 90 lượt kiểm thử HITL thực địa (FTEST), nhóm ghi nhận minh bạch 4 nhóm lỗi điển hình cần xử lý trong phiên bản kế tiếp:"
    )
    _add_bullet(doc, "1. Lỗi bỏ sót trường SĐT khi OCR trả rỗng (BTEST_011): ", "Luật R1A hiện chỉ kiểm tra định dạng khi chuỗi SĐT khác rỗng; do đó nếu OCR bỏ sót toàn bộ dòng SĐT trên T04, vi phạm SĐT 8 chữ số không bị gắn cờ.")
    _add_bullet(doc, "2. Lỗi nhiễm chuỗi tên trường từ dòng email bị nhầm ký tự '@' (FTEST_009, BTEST_008–009): ", "Trên đơn T03, OCR đọc nhầm '@' thành '0' hoặc 'A' (ví dụ '251106610student.hcmute.edu.vn') làm kích hoạt cảnh báo R17 (sai định dạng email), đồng thời dòng chứa chuỗi 'hcmute' bị ánh xạ nhầm vào trường school_name khiến luật R1B tưởng nhầm là tên trường lịch sử sau mốc 01/01/2026.")
    _add_bullet(doc, "3. Khuyết 2 mã học phần Anh văn nâng cao trong danh mục CTĐT mẫu (FTEST_019, BTEST_019–021): ", "Trên đơn T07, AI trích xuất chính xác đủ 5 mã học phần từ ENGL130137 đến ENGL530537, nhưng từ điển danh mục CTĐT mẫu mới chỉ liệt kê tới Anh văn 3 (ENGL330337) nên R41 phát cảnh báo WARNING cho ENGL430437 và ENGL530537.")
    _add_bullet(doc, "4. Đặc thù biểu mẫu T06_BAN_SAO_SO_GOC: ", "Phôi đơn xin cấp bản sao từ sổ gốc dành cho cựu sinh viên vốn không in ô MSSV trên biểu mẫu giấy, do đó đối chiếu nhãn tự động theo danh sách sinh viên gốc cần tách biệt không tính lỗi thiếu MSSV cho T06.")

    # --- 3.6 RQ4 REAL 90-TRIAL HITL ---
    _add_h2(doc, "3.6. Kết quả giải quyết RQ4: Thực nghiệm bấm giờ HITL đối chứng chéo 90 lượt")
    _add_body(
        doc,
        "Để đánh giá khách quan hiệu quả thực tiễn của cơ chế Human-in-the-Loop và khắc phục hoàn toàn hạn chế ước lượng cảm tính, nhóm thiết kế giao thức đo kiểm công bằng đối chứng chéo (Counterbalanced Protocol — pipeline/hitl_fair_protocol.py) cùng phần mềm bấm giờ tự động 5 giai đoạn (hitl_timer_app.py). "
        "Ba người tham gia độc lập (P01_Tester1, P02_Tester2, P03_Tester3) mỗi người thực hiện 30 lượt đo trên 30 hồ sơ khác nhau: 15 hồ sơ theo quy trình Thủ công hoàn toàn (MANUAL — tự đọc ảnh gốc, gõ toàn bộ trường và tự thẩm định quy chế) và 15 hồ sơ hoàn toàn khác theo quy trình AI + HITL (0 hồ sơ trùng lặp giữa hai chế độ trên cùng một người → 0 vi phạm hiệu ứng nhớ Memory Bias). "
        "Tổng cộng 90 lượt đo thực tế (45 MANUAL + 45 AI_HITL) đã hoàn tất đầy đủ với log thô lưu tại hitl_raw_timing_logs.csv và được chấm điểm độc lập với nhãn gốc (Independent GT). Kết quả tổng hợp được trình bày tại Bảng 3.6, Bảng 3.7 và Hình 3.6."
    )
    _add_table_caption(doc, "Bảng 3.6: Tổng hợp kết quả thực nghiệm bấm giờ HITL đối chứng chéo 90 lượt thực tế (N = 3 người tham gia)")
    _add_styled_table(
        doc,
        ["Tiêu chí đo lường thực nghiệm", "Thủ công (MANUAL, n=45)", "AI + HITL (n=45)", "Mức cải thiện / Ý nghĩa"],
        [
            ["Tổng thời gian 1 hồ sơ — Trung vị (Median)", "105.71 giây", "91.52 giây (gồm chờ AI)", "Giảm 13.42% tổng thời gian (đồng bộ)"],
            ["Tổng thời gian 1 hồ sơ — Trung bình ± SD", "103.12 ± 46.18 giây", "98.10 ± 33.87 giây", "Giảm 4.86% tổng thời gian (đồng bộ)"],
            ["Thời gian thao tác thực tế của người (Review+Edit+Confirm) — Trung vị", "105.50 giây", "35.75 giây", "Giảm 66.11% công sức con người"],
            ["Thời gian thao tác thực tế của người (Review+Edit+Confirm) — Trung bình", "102.92 giây", "39.20 giây", "Giảm 61.91% công sức con người"],
            ["Phân rã 5 giai đoạn trung bình (AI + HITL)", "Tải 0.2s | Đọc 9.3s | Gõ 93.1s | Lưu 0.5s", "Tải 0.4s | Chờ AI 58.5s | Rà soát 29.0s | Sửa 8.1s | Lưu 2.1s", "59.6% tổng thời gian là chờ AI chạy đồng bộ"],
            ["Tỷ lệ trường tự động không cần sửa (Field-level)", "0.00% (gõ tay 100%)", "98.21% (1.368 / 1.393 ô)", "Giảm 98.21% thao tác gõ ô trường"],
            ["Số ô người dùng phải chỉnh sửa TB / hồ sơ", "17.29 ô / hồ sơ", "0.56 ô / hồ sơ", "Chỉ hiệu chỉnh ngoại lệ dưới 1 ô/hồ sơ"],
            ["Tỷ lệ hồ sơ không cần sửa ô nào (Zero-edit)", "0.00% (0 / 45)", "68.89% (31 / 45 hồ sơ)", "Chi phí rà soát mắt Zero-edit TB: 32.23 giây"],
            ["An toàn chặn vi phạm thật (FTEST_012, FTEST_021)", "Lọt 2 / 2 lượt FTEST_021 (chấp thuận sai VALID)", "Chặn 3 / 3 lượt vi phạm (FAR = 0.00%)", "AI+HITL loại trừ bỏ sót lỗi MSSV 7 số do mắt người"],
            ["Khớp tuyệt đối theo Independent GT (toàn bộ 45 lượt)", "38 / 45 (84.4%) | Phán quyết 43 / 45", "27 / 45 (60.0%) | Phán quyết 33 / 45", "17/18 ca lệch là cảnh báo bảo thủ (T03, T07) & T06 khuyết ô MSSV"],
        ],
        col_widths_cm=[4.6, 3.2, 3.6, 4.1],
        font_size=9.2,
    )

    _add_table_caption(doc, "Bảng 3.7: Kết quả đối chứng chi tiết theo từng người tham gia (P01, P02, P03 — mỗi người 15 MANUAL + 15 AI_HITL)")
    _add_styled_table(
        doc,
        ["Người tham gia", "MANUAL Tổng TV (s)", "AI+HITL Tổng TV (s)", "Giảm Tổng TV (%)", "AI+HITL Thao tác người TV (s)", "Giảm công sức người (%)", "Số ô sửa TB (AI+HITL)"],
        [
            ["P01_Tester1 (15 + 15)", "118.63", "91.94", "-22.50%", "33.90", "-71.39%", "0.27 ô"],
            ["P02_Tester2 (15 + 15)", "101.54", "85.85", "-15.45%", "39.61", "-60.90%", "0.67 ô"],
            ["P03_Tester3 (15 + 15)", "100.43", "91.52", "-8.87%", "41.05", "-59.06%", "0.73 ô"],
            ["Toàn bộ N = 3 (90 lượt)", "105.71", "91.52", "-13.42%", "35.75", "-66.11%", "0.56 ô"],
        ],
        col_widths_cm=[3.2, 2.0, 2.1, 1.9, 2.4, 2.1, 1.8],
        font_size=9.3,
        center_cols=[1, 2, 3, 4, 5, 6],
        bold_last_row=True,
    )
    _add_figure(doc, IMG_HITL, "Hình 3.6: Phân rã 5 giai đoạn thời gian và so sánh trung vị theo từng người tham gia trong thực nghiệm HITL 90 lượt", width_cm=15.2)

    _add_body(
        doc,
        "Ba phát hiện khoa học trọng tâm từ thực nghiệm HITL 90 lượt: "
        "(1) Bóc tách nút thắt đồng bộ: tổng thời gian chờ từ đầu đến cuối chỉ giảm 13.42% theo trung vị (105.71s → 91.52s) vì công cụ bấm giờ thực thi AI đồng bộ khiến người kiểm thử phải ngồi chờ trung bình 58.5 giây/hồ sơ (chiếm 59.6% tổng thời gian AI+HITL). Khi tách riêng công sức thao tác thực sự của con người (Rà soát 29.0s + Sửa 8.1s + Xác nhận 2.1s), thời gian giảm mạnh -66.11% theo trung vị (105.50s → 35.75s) và ổn định ở cả 3 người tham gia (-59.1% đến -71.4%). Do đó, chỉ cần chuyển suy luận AI sang hàng đợi chạy nền bất đồng bộ (xử lý trước khi cán bộ mở danh sách duyệt), hệ thống sẽ hiện thực hóa trọn vẹn mức tiết kiệm ~62–66% năng suất vận hành. "
        "(2) Giá trị an toàn quy chế vượt trội: trên hồ sơ gài lỗi FTEST_021 (MSSV chỉ có 7 chữ số '2211590'), cả 2/2 lượt nhập tay thủ công (P01 và P03) đều bỏ sót thiếu 1 chữ số và kết luận sai là VALID; ngược lại, AI + HITL phát hiện chính xác và chặn INVALID ở 100% lượt đo vi phạm (0/3 ca vi phạm bị lọt trên FTEST_021 và FTEST_012). "
        "(3) Giải trình minh bạch chỉ số khớp GT sau HITL (27/45 tuyệt đối, 33/45 phán quyết): trong 18 ca không khớp nhãn sạch kỳ vọng, có 5 ca thuộc T06_BAN_SAO_SO_GOC (phôi đơn thực tế không in ô MSSV nên AI và người đều để trống), 12 ca phát cảnh báo bảo thủ WARNING (chủ yếu do hai lỗi phần mềm đã chỉ rõ ở mục 3.5: [R17]/[R1B] trên T03 và [R41] thiếu ENGL430437/530537 trên T07), và chỉ duy nhất 1 ca người kiểm thử bỏ sót chỉnh sửa (FTEST_003)."
    )

    # --- 3.7 RQ5 ONNX + End-to-End Hardware Benchmark ---
    _add_h2(doc, "3.7. Kết quả giải quyết RQ5: Tối ưu hóa ONNX Runtime, kiểm chứng độ trung thực và độ trễ End-to-End")
    _add_body(
        doc,
        "Nhóm đo đạc riêng tầng YOLOv11n giữa PyTorch Native (.pt) và ONNX Runtime (.onnx) qua 50 lần lặp độc lập sau 10 lần warmup (Bảng 3.8), đồng thời kiểm chứng độ trung thực đầu ra giữa hai backend (pytorch_vs_onnx_fidelity_check.csv) và đo độ trễ toàn quy trình End-to-End trên cả CPU và GPU (end_to_end_latency_hardware_benchmark.csv, Bảng 3.9)."
    )
    _add_table_caption(doc, "Bảng 3.8: Benchmark hiệu năng suy luận riêng mô hình YOLOv11n — PyTorch Native (.pt) vs ONNX Runtime (.onnx), 50 lần đo")
    _add_styled_table(
        doc,
        ["Độ phân giải", "Engine", "Phần cứng", "Latency TB ± SD (ms)", "P50 (ms)", "P95 (ms)", "FPS", "Kích thước", "Tăng tốc"],
        [
            ["1280 × 1280", "PyTorch (.pt)", "GPU (RTX 3050 Ti)", "20.43 ± 3.35", "19.50", "26.72", "49.0", "5.27 MB", "1.00× (Base)"],
            ["1280 × 1280", "ONNX (.onnx)", "GPU (CUDA EP)", "29.19 ± 2.25", "28.55", "33.06", "34.3", "9.95 MB", "0.70× (Memcpy)"],
            ["1280 × 1280", "PyTorch (.pt)", "CPU (i5-12500H)", "255.22 ± 12.61", "252.53", "276.06", "3.9", "5.27 MB", "1.00× (Base)"],
            ["1280 × 1280", "ONNX (.onnx)", "CPU (CPU EP)", "208.97 ± 13.78", "210.35", "228.57", "4.8", "9.95 MB", "1.22× CPU"],
            ["640 × 640", "PyTorch (.pt)", "GPU (RTX 3050 Ti)", "19.36 ± 3.52", "18.20", "26.27", "51.6", "5.27 MB", "1.00× (Base)"],
            ["640 × 640", "ONNX (.onnx)", "GPU (CUDA EP)", "10.67 ± 1.18", "10.50", "12.61", "93.7", "9.95 MB", "1.81× GPU"],
            ["640 × 640", "PyTorch (.pt)", "CPU (i5-12500H)", "106.83 ± 6.83", "104.19", "118.85", "9.4", "5.27 MB", "1.00× (Base)"],
            ["640 × 640", "ONNX (.onnx)", "CPU (CPU EP)", "43.24 ± 3.41", "43.56", "48.52", "23.1", "9.95 MB", "2.47× CPU"],
        ],
        col_widths_cm=[1.9, 1.8, 2.3, 2.3, 1.3, 1.3, 1.1, 1.5, 2.0],
        font_size=8.6,
        center_cols=[0, 3, 4, 5, 6, 7, 8],
    )

    _add_table_caption(doc, "Bảng 3.9: Độ trễ toàn quy trình End-to-End (imgsz = 1280, batch = 1) trên CPU văn phòng và GPU Laptop")
    _add_styled_table(
        doc,
        ["Mẫu hồ sơ đại diện", "CPU PyTorch (s)", "CPU ONNX (s)", "GPU PyTorch (s)", "GPU ONNX (s)", "Độ khớp PT ↔ ONNX"],
        [
            ["Đơn điểm I sạch (T01, diem_i_046)", "80.20", "28.79", "8.06", "9.41", "25/25 hộp (IoU 1.0, Δconf ≤ 2e-6)"],
            ["Đơn bảo lưu sạch (T05, bao_luu_024)", "29.47", "54.22", "8.46", "9.76", "41/41 hộp (IoU 1.0, Δconf ≤ 3e-6)"],
            ["Ảnh camera thật (T01, REAL_005)", "37.51", "78.30", "9.79", "9.21", "13/13 hộp (IoU 1.0, Δconf ≤ 2e-6)"],
            ["Ảnh camera khó (T01, REAL_009)", "36.35", "28.77", "10.68", "10.08", "19/19 hộp (IoU 1.0, Δconf ≤ 1e-6)"],
            ["Bảng điểm sạch (T10, transcript_046)", "50.74", "39.05", "15.67", "14.22", "Phán quyết VALID trùng khớp 100%"],
        ],
        col_widths_cm=[4.5, 1.9, 1.9, 1.9, 1.9, 3.4],
        font_size=9.0,
        center_cols=[1, 2, 3, 4],
    )
    _add_body(
        doc,
        "Nhận xét kỹ thuật về hiệu năng triển khai: Quá trình xuất ONNX bảo toàn độ trung thực tuyệt đối (98/98 hộp biên trên 4 mẫu đối chứng đạt Mean IoU = 1.000, sai lệch xác suất lớn nhất chỉ 3×10⁻⁶ và 100% phán quyết giống hệt PyTorch). "
        "Tuy nhiên, Bảng 3.9 làm rõ một phát hiện kỹ thuật quan trọng: trong khi riêng tầng YOLOv11n chỉ tốn 0.13–0.63 giây trên CPU và 0.05–0.30 giây trên GPU (Rule Engine chỉ tốn < 3 ms), thì độ trễ toàn quy trình End-to-End nằm ở mức 8.06–15.67 giây trên GPU RTX 3050 Ti và 28.77–80.20 giây trên CPU Core i5-12500H do nút thắt thực sự nằm ở chuỗi tiền xử lý hình ảnh và gọi tuần tự mô hình VietOCR nhiều chục dòng văn bản/ô bảng trên từng trang. "
        "Phát hiện này giải thích nhất quán con số chờ AI trung bình 58.5 giây trong thực nghiệm HITL (khi bật tiền xử lý trên ảnh chụp độ phân giải cao) và định hướng rõ giải pháp tối ưu hóa ở giai đoạn tiếp theo là gom lô (batching) VietOCR sang ONNX và chạy hàng đợi nền bất đồng bộ."
    )

    # --- 3.8 GHI NHẬN HẬU KIỂM & BẢN VÁ DEMO v2.7 (TÁCH BIỆT TẬP MÙ) ---
    _add_h2(doc, "3.8. Ghi nhận Hậu kiểm và Bản vá cho phiên bản Demo (v2.7 — Tách biệt khỏi tập mù đóng băng)")
    _add_body(
        doc,
        "Nguyên tắc trung thực khoa học: Toàn bộ các con số kiểm thử mù đã trình bày tại Mục 3.4 (20/30 pre-HITL và 75.14% cấp trường ở Tầng 1; 18/30 và 73.86% ở Tầng 2; FAR 1/2 do BTEST_011) được GIỮ NGUYÊN theo đúng một lần chạy đóng băng duy nhất. "
        "Sau khi hoàn tất vòng kiểm thử mù và tiến hành rà soát mã nguồn độc lập (code audit), nhóm phát hiện và vá triệt để 4 nhóm lỗi kỹ thuật cho phiên bản Demo trực tiếp (v2.7). "
        "Các kết quả kiểm thử hồi quy dưới đây được tách riêng hoàn toàn khỏi bảng kiểm thử mù:"
    )
    _add_bullet(
        doc,
        "1. Khắc phục dương tính giả Chữ ký & Mộc đỏ và kiểm chứng đối chứng không vòng tròn (pipeline/verify_sig_stamp_pos_neg.py): ",
        "Loại bỏ phép giãn ngang dilate(14,7) (vốn gộp chữ in thành ~20 vùng chữ ký ảo trên BTEST_020) và loại bỏ HoughCircles(param2=42) (vốn sinh mộc ảo khi đã xóa mộc). "
        "Thay thế bằng phân tích thành phần liên thông nét bút viết tay liền mạch (cho phép chữ ký cỡ nhỏ khi đứng cô lập trên nền giấy trống để bắt đúng ảnh chụp thật FTEST_021_IMG_3008.jpg) kết hợp kiểm tra đường bao tròn khép kín. "
        "Để tránh sai lệch xóa vòng tròn (circular erasure), ảnh Negative được tạo từ bộ tọa độ Ground-Truth cố định sig_stamp_ground_truth_boxes.json (chỉ xóa trung bình 1.07% diện tích trang giấy, giữ nguyên 98.9% văn bản in) và chạy đối chứng đồng thời giữa bản cũ (LEGACY pre-v2.4) với bản v2.7."
    )
    _add_table_caption(doc, "Bảng 3.9: Đối chứng kiểm chứng Positive + Negative không vòng tròn (LEGACY pre-v2.4 vs v2.7 — Nội miền hậu kiểm)")
    _add_styled_table(
        doc,
        ["Tập kiểm chứng (xóa GT cố định ~1.07% trang)", "LEGACY Sig/Stamp TNR", "v2.7 Sig/Stamp TNR", "v2.7 Exact-Count", "v2.7 Chặn R32/R33"],
        [
            ["BTEST_CLEAN (27 Pos + 27 Neg)", "0.0% / 11.1%", "100.0% / 100.0%", "27/27 (100.0%)", "100% / 100%"],
            ["BTEST_SIMSCAN (27 Pos + 27 Neg)", "0.0% / 11.1%", "100.0% / 100.0%", "27/27 (100.0%)", "100% / 100%"],
            ["FTEST_REAL_SCANNED (27 Pos + 27 Neg, in đen trắng)", "11.1% / 11.1%", "100.0% / 100.0%", "24/27 (88.9%)*", "100% / 100%"],
            ["Demo ảnh thật FTEST_021_IMG_3008 (raw & scan())", "Báo nhầm 6–7 ký, 2 mộc", "0 ký, 0 mộc", "1/1 ký & 1/1 mộc", "100% (R32 & R33)"],
        ],
        col_widths_cm=[5.2, 2.7, 2.7, 2.5, 2.4],
        font_size=8.8,
        center_cols=[1, 2, 3, 4],
    )
    _add_body(
        doc,
        "Lưu ý phương pháp luận: (i) Bài kiểm chứng 162 lượt sử dụng mẫu chữ ký sẵn có và xóa vùng nội miền nên chưa thay thế tập chữ ký viết tay đa dạng độc lập; "
        "(ii) Trên 3 bản in laser đen trắng T08 (FTEST_022–024), chữ ký Trưởng khoa đè trực tiếp trong mộc đen nên không tách riêng được bằng màu (đạt 2/3 chữ ký ngoài, Presence 27/27 = 100%, Exact-Count 24/27 = 88.9%).",
    )
    _add_bullet(
        doc,
        "2. Đóng lỗ hổng Fail-Open và đồng bộ danh mục học phần (rule_engine.py & inference_engine.py): ",
        "Bổ sung luật [R34 - WARNING] chuyển HITL khi thiếu SĐT trên đủ 8/8 biểu mẫu có in ô SĐT (T01, T03, T04, T05, T06, T07, T08, T09 — chặn ca BTEST_011; không ép SĐT trên T02 vì phôi T02 thực tế không in ô SĐT); "
        "bổ sung [R4C - WARNING] khi thiếu điểm hoặc mã môn trên hai đơn chuyển điểm T04/T07 (chặn ca BTEST_021 simscan bị sót điểm); đồng bộ đủ Anh văn 1–5 (ENGL130137–ENGL530537) và sửa bộ lọc đường kẻ dọc bảng T07 đọc đủ 5/5 điểm 10 (BTEST_019/021 chuẩn đạt VALID 100%). "
        "Kiểm thử hồi quy sau bản vá đạt 23/30 (bản sạch) và 21/30 (bản quét giả lập), FAR = 0/2 (0.00%), 60/60 ca biên gốc + 14/14 ca kiểm thử luật hậu kiểm (test_post_audit_rules.py) đều đạt 100%."
    )
    _add_bullet(
        doc,
        "3. Nhất quán định vị Trợ lý HITL & hiệu chỉnh giao diện (app.py): ",
        "Loại bỏ cụm 'tự động tiếp nhận', thay bằng 'Hồ sơ hợp lệ theo quy chế — đề xuất tiếp nhận (cán bộ xác nhận cuối)'; gắn nhãn động 'Nơi cấp chứng chỉ' cho trường pob trên T07; chuẩn hóa ký tự '&' trong tên khoa ('Hóa học & Thực phẩm'); tách rõ nhãn '(Benchmark 90 lượt)' cho KPI tham chiếu; bổ sung cảnh báo nhắc bật Auto-Scanner khi nạp ảnh chụp camera; đọc động phiên bản PyTorch/ONNX và sửa nhãn thanh trượt Confidence. "
        "Đồng thời ghi nhận cách đếm lặp 2 cột mã môn giống nhau (cũ/mới) trong manifest của T04/T05 khiến chỉ số mã học phần 71% trong CSV mù đóng băng là mức đánh giá bảo thủ."
    )

    # =========================================================================
    # CHƯƠNG 4: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN
    # =========================================================================
    _add_h1(doc, "CHƯƠNG 4: KẾT LUẬN, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN", page_break=True)

    _add_h2(doc, "4.1. Các kết quả chính đạt được")
    _add_body(doc, "Qua 8 tuần triển khai nghiên cứu, thực nghiệm và kiểm thử nghiêm ngặt, đề tài đã hoàn thành toàn diện các mục tiêu đề ra:")
    _add_bullet(doc, "1. Xây dựng hoàn chỉnh hệ thống HCMUTE DocAI cho 10 nhóm biểu mẫu (T01–T10): ", "Tích hợp khép kín từ tiền xử lý kiểu CamScanner, phát hiện bố cục YOLOv11n, nhận dạng tiếng Việt VietOCR, căn đường kẻ dọc bảng điểm OpenCV đến Động cơ quy chế và ứng dụng Web Streamlit đóng gói 1-click.")
    _add_bullet(doc, "2. Chứng minh hiệu quả huấn luyện học sâu (RQ1 & RQ2): ", "Fine-tuning VietOCR nâng Exact Match từ 51.67% lên 69.78% (+18.11%) và giảm CER từ 50.62% xuống 42.98% (-7.64%) trên 867 mẫu độc lập; Domain Adaptation YOLOv11n nâng mAP@0.5 từ 10.53% lên 34.72% (+24.19%, gấp 3.30×) và Recall từ 14.89% lên 34.11% (+19.22%).")
    _add_bullet(doc, "3. Kiểm chứng khoa học không rò rỉ dữ liệu qua 3 tầng đánh giá (RQ3): ", "Trên bộ kiểm thử mù hoàn toàn mới chạy đúng 1 lần (BTEST_001–030), hệ thống đạt 75.14% (tài liệu số) và 73.86% (mô phỏng quét nhẹ, chỉ giảm -1.28%) ở cấp trường, nhận diện dấu hiệu chữ ký & mộc đỏ đạt 27/27 (100%), và định vị rõ phạm vi triển khai chuẩn cho Phòng Đào tạo.")
    _add_bullet(doc, "4. Khẳng định an toàn quy chế và giá trị thực tiễn qua 60 ca biên & 90 lượt HITL thật (RQ4): ", "Rule Engine độc lập đạt 60/60 (100%, FAR = 0.00%, FRR = 0.00%). Thực nghiệm bấm giờ 90 lượt (N = 3, 0 vi phạm Memory Bias) chứng minh công sức thao tác người giảm 66.11% theo trung vị (105.50s → 35.75s), mức tự động hóa cấp trường đạt 98.21% (0.56 ô sửa/hồ sơ), và đặc biệt chặn 100% lỗi vi phạm (0% FAR) trong khi nhập tay thủ công bỏ sót lỗi MSSV 7 chữ số trên FTEST_021 ở 2/2 lượt.")
    _add_bullet(doc, "5. Tối ưu hóa triển khai ONNX Runtime (RQ5): ", "Tăng tốc riêng tầng YOLOv11n đạt 1.22×–2.47× trên CPU văn phòng với độ khớp hộp biên 100.0% (Mean IoU = 1.000), đồng thời định lượng minh bạch độ trễ toàn quy trình trên CPU và GPU.")

    _add_h2(doc, "4.2. Các hạn chế còn tồn tại")
    _add_body(doc, "Trên tinh thần khoa học thẳng thắn, nhóm nhận diện 4 hạn chế hiện hữu của hệ thống:")
    _add_bullet(doc, "Khoảng cách miền trên ảnh chụp camera cầm tay: ", "Trên 30 tờ giấy chụp tay thực địa có bóng đổ mạnh, cong giấy và bảng điểm ghép nhiều trang (Tầng 3b), tỷ lệ thẩm định đúng trước HITL mới đạt 8/30 (26.67%) và cấp trường đạt 52.15%, thấp hơn đáng kể so với bản quét chuẩn và bản số.")
    _add_bullet(doc, "Độ trễ chờ suy luận AI đồng bộ còn cao: ", "Trong chế độ chạy tuần tự đồng bộ trên giao diện HITL, người dùng phải chờ trung bình 58.5 giây/hồ sơ do VietOCR xử lý từng dòng/ô liên tiếp trên ảnh độ phân giải cao, làm giảm mức tiết kiệm tổng thời gian thực tế xuống còn 13.42% theo trung vị.")
    _add_bullet(doc, "Kiểm chứng chữ ký/mộc còn ở phạm vi nội miền và giới hạn bản in đen trắng T08: ", "Bài kiểm chứng Pos+Neg v2.7 (162 lượt) dù đã tách tọa độ xóa độc lập (LEGACY 0–11.1% vs v2.7 100% TNR) nhưng vẫn dùng mẫu chữ ký in sẵn nội miền; ngoài ra trên 3 bản in laser đen trắng T08 (FTEST_022–024), chữ ký đen đè trực tiếp trong mộc đen chưa tách riêng được (2/3 chữ ký). Các lỗi biên trước đó (BTEST_011, danh mục ENGL4–5, Fail-Open điểm T04/T07) đã được vá ở bản Demo v2.7 (Mục 3.8) nhưng cần chạy một đợt kiểm thử mù mới trên tập dữ liệu hoàn toàn mới để khẳng định tổng quát hóa.")
    _add_bullet(doc, "Giới hạn xác thực pháp lý thị giác: ", "Hệ thống được định vị là trợ lý tiền thẩm định có hậu kiểm (HITL), tầng thị giác máy tính chỉ dừng ở mức phát hiện dấu hiệu có/không có nét mực chữ ký và con dấu, chưa thực hiện giám định sinh trắc học định danh người ký hoặc chống giả mạo con dấu.")

    _add_h2(doc, "4.3. Hướng nghiên cứu và phát triển tiếp theo")
    _add_bullet(doc, "1. Kiến trúc hàng đợi bất đồng bộ và tối ưu hóa VietOCR theo lô (Batch / ONNX): ", "Tách tiến trình suy luận AI chạy nền ngay khi sinh viên nộp hồ sơ trên cổng trực tuyến, đồng thời chuyển đổi bộ mã hóa/giải mã VietOCR sang ONNX chạy theo lô nhằm triệt tiêu 58.5 giây chờ đồng bộ và hiện thực hóa mức tăng năng suất > 60% cho chuyên viên.")
    _add_bullet(doc, "2. Tập kiểm thử mù mới với chữ ký viết tay đa dạng & đối chứng quét CamScanner thực địa: ", "Thu thập tập hồ sơ mới độc lập gồm đa dạng chữ ký viết tay thật, hồ sơ cố ý chưa ký/chưa đóng mộc thật ngoài miền và chạy kiểm thử mù 1 lần cho bản v2.7 kết hợp quét bằng CamScanner/Adobe Scan.")
    _add_bullet(doc, "3. Khảo sát mô hình đa phương thức (Vision-Language Models) và tích hợp hệ thống trường: ", "Nghiên cứu tinh chỉnh các kiến trúc End-to-End gọn nhẹ (LayoutLMv3, Donut hoặc VLM lượng tử hóa cục bộ) để giảm lan truyền sai số nhiều tầng, mở rộng xác thực sinh trắc học chữ ký và đóng gói dịch vụ REST API / Docker tích hợp với CSDL đào tạo chính thức của HCMUTE.")

    # =========================================================================
    # TÀI LIỆU THAM KHẢO
    # =========================================================================
    _add_h1(doc, "DANH MỤC TÀI LIỆU THAM KHẢO", page_break=True)
    refs = [
        "[1] Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 779–788.",
        "[2] Jocher, G., Qiu, J., et al. (2024). Ultralytics YOLO11: State-of-the-Art Real-Time Object Detection and Segmentation. Ultralytics Inc., https://github.com/ultralytics/ultralytics.",
        "[3] Pham, B. Q., et al. (2021). VietOCR: Fast and Accurate Optical Character Recognition for Vietnamese using CNN-Transformer Architecture. GitHub Repository: https://github.com/pbcquoc/vietocr.",
        "[4] Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems (NeurIPS), Vol. 30.",
        "[5] Huang, Y., Lv, T., Cui, L., Lu, Y., & Wei, F. (2022). LayoutLMv3: Pre-training for Document AI with Unified Text and Image Masking. Proceedings of the 30th ACM International Conference on Multimedia (ACM MM '22), pp. 4083–4091.",
        "[6] Kim, G., Hong, T., Yim, M., Nam, J., Park, J., Yim, J., Hwang, W., Yun, S., Han, D., & Park, S. (2022). OCR-free Document Understanding Transformer (Donut). European Conference on Computer Vision (ECCV), pp. 498–517.",
        "[7] Bai, J., Bai, S., Yang, S., Wang, S., Tan, S., Wang, P., et al. (2023). Qwen-VL: A Versatile Vision-Language Model for Understanding, Localization, Text Reading, and Beyond. arXiv preprint arXiv:2308.12966.",
        "[8] Trường Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh (tiền thân: Trường Đại học Sư phạm Kỹ thuật TP.HCM). Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ và Bộ biểu mẫu học vụ ISO 9001:2015 của Phòng Đào tạo.",
        "[9] Chính phủ nước Cộng hòa Xã hội Chủ nghĩa Việt Nam (2023). Nghị định số 13/2023/NĐ-CP về Bảo vệ dữ liệu cá nhân. Ban hành ngày 17/04/2023.",
        "[10] ONNX Runtime Developers (2024). ONNX Runtime: Cross-platform, High Performance ML Inferencing and Training Accelerator. Microsoft Corporation, https://onnxruntime.ai.",
        "[11] Bradski, G. (2000). The OpenCV Library. Dr. Dobb's Journal of Software Tools, https://opencv.org.",
    ]
    for rf in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.2
        r = p.add_run(rf)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.color.rgb = TEXT_DARK

    doc.save(output_path)
    print(f"[OK] Đã xuất bản thảo tiểu luận: {output_path}")

    if os.path.exists(DEMO_DIR):
        dst = os.path.join(DEMO_DIR, os.path.basename(output_path))
        shutil.copy2(output_path, dst)
        print(f"[OK] Đã đồng bộ sang Demo Package: {dst}")


if __name__ == "__main__":
    build_thesis_docx()
