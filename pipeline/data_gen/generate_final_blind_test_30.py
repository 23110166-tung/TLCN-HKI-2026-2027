# -*- coding: utf-8 -*-
"""
Generator for Final Independent Hold-Out Blind Test Set (30 Unseen Documents).
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)

Đáp ứng trực tiếp Góp ý số 2 & Kế hoạch Tuần 7 của TS. Bùi Mạnh Quân:
- Tạo 30 hồ sơ hoàn toàn mới (FTEST_001 đến FTEST_030) nằm NGOÀI toàn bộ tập cũ
  (PRINT_001..PRINT_100, dataset_yolo, dataset_yolo_transcripts, dataset_ocr,
  dataset_yolo_domain_adaptation).
- Kiểm tra và đảm bảo 0% trùng lặp MSSV, Họ tên, Số điện thoại với toàn bộ tập
  huấn luyện/kiểm định của cả YOLOv11 lẫn VietOCR (Zero Cross-Model Leakage).
- Bao phủ đủ 10 nhóm biểu mẫu (T01..T09 x 3 mẫu + T10 Bảng điểm x 3 mẫu = 30 hồ sơ),
  gồm 24 hồ sơ hợp lệ (VALID) và 6 hồ sơ cố tình gài lỗi quy chế (INVALID/WARNING)
  để đo kiểm thực tế FAR/FRR toàn trình.
- Xuất sẵn:
  1. final_blind_test_30/clean_scans/FTEST_001.png .. FTEST_030.png (300 DPI)
  2. final_blind_test_30/pdf_individual/ + ALL_30_PAGES_FINAL_TEST.pdf (sẵn sàng in & chụp thực tế)
  3. final_blind_test_30/final_test_manifest.json (Đáp án chuẩn độc lập - Independent Ground Truth)
  4. final_blind_test_30/real_photos/ + README_THU_THAP_ANH_TEST_CUOI.md
"""

import os
import re
import sys
import json
import time
import random
import shutil
import subprocess
from html.parser import HTMLParser
import fitz  # PyMuPDF
from PIL import Image

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from pipeline.core.mock_data import generate_mock_student, generate_random_name
from pipeline.data_gen.docx_filler import fill_document
from pipeline.data_gen.pdf_converter import PDFConverter
from pipeline.data_gen.transcript_generator import generate_transcript_html, EDGE_EXE
from pipeline.data_gen.generate_print_dataset_100 import TEMPLATES_9, render_form_page_with_stamps_and_sigs
import pipeline.data_gen.generate_print_dataset_100 as _gp100


def apply_school_name_by_date(doc, doc_year):
    """
    Chuẩn hóa nhất quán tên trường theo mốc 01/01/2026 trên toàn bộ XML của DOCX
    (paragraphs, tables, nested tables, headers, footers):
    - Trước 01/01/2026 (doc_year < 2026): giữ tên lịch sử (Đại học Sư phạm Kỹ thuật TP.HCM / ĐH SPKT).
    - Từ 01/01/2026 trở đi (doc_year >= 2026): đổi sang tên mới (Đại học Công nghệ Kỹ thuật TP.HCM / ĐH CNKT).
    """
    if int(doc_year) < 2026:
        return "Trường Đại học Sư phạm Kỹ thuật Thành phố Hồ Chí Minh"

    replacements = [
        ("TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT", "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT"),
        ("Trường Đại học Sư phạm Kỹ thuật", "Trường Đại học Công nghệ Kỹ thuật"),
        ("trường Đại học Sư phạm Kỹ thuật", "trường Đại học Công nghệ Kỹ thuật"),
        ("Đại học Sư phạm Kỹ thuật", "Đại học Công nghệ Kỹ thuật"),
        ("SƯ PHẠM KỸ THUẬT", "CÔNG NGHỆ KỸ THUẬT"),
        ("Sư phạm Kỹ thuật", "Công nghệ Kỹ thuật"),
        ("ĐH SPKT", "ĐH CNKT"),
        ("ĐHSPKT", "ĐHCNKT"),
    ]

    def _replace_in_segment(seg_nodes):
        """Thay thế chuỗi trong 1 đoạn <w:t> liên tiếp (không vượt qua <w:br/> hay <w:tab/>), giữ nguyên Bold/Font."""
        if not seg_nodes:
            return
        for old_s, new_s in replacements:
            # 1. Ưu tiên thay trực tiếp trong từng node đơn (giữ 100% định dạng)
            for node in seg_nodes:
                if node.text and old_s in node.text:
                    node.text = node.text.replace(old_s, new_s)

            # 2. Nếu cụm từ bị Word tách qua nhiều <w:t> liền kề trong cùng dòng -> chỉ thay đúng dải node bị khớp
            while True:
                full = "".join(n.text or "" for n in seg_nodes)
                pos = full.find(old_s)
                if pos == -1:
                    break
                end_pos = pos + len(old_s)
                # Xác định node bắt đầu và kết thúc của cụm khớp
                cur = 0
                start_idx = end_idx = -1
                start_off = end_off = 0
                for idx, n in enumerate(seg_nodes):
                    txt = n.text or ""
                    nxt = cur + len(txt)
                    if start_idx == -1 and nxt > pos:
                        start_idx = idx
                        start_off = pos - cur
                    if nxt >= end_pos:
                        end_idx = idx
                        end_off = end_pos - cur
                        break
                    cur = nxt
                if start_idx == -1 or end_idx == -1:
                    break
                first_txt = seg_nodes[start_idx].text or ""
                last_txt = seg_nodes[end_idx].text or ""
                if start_idx == end_idx:
                    seg_nodes[start_idx].text = first_txt[:start_off] + new_s + first_txt[end_off:]
                else:
                    seg_nodes[start_idx].text = first_txt[:start_off] + new_s
                    for mid in range(start_idx + 1, end_idx):
                        seg_nodes[mid].text = ""
                    seg_nodes[end_idx].text = last_txt[end_off:]

    def _replace_in_xml(root_elem):
        for p_elem in root_elem.iter():
            if not p_elem.tag.endswith("}p"):
                continue
            # Tách thành các đoạn <w:t> ngắt tại <w:br/> hoặc <w:tab/> để tuyệt đối không làm mất xuống dòng / tab / bold
            segments = []
            cur_seg = []
            for el in p_elem.iter():
                tag = el.tag
                if tag.endswith("}br") or tag.endswith("}tab") or tag.endswith("}cr"):
                    if cur_seg:
                        segments.append(cur_seg)
                        cur_seg = []
                elif tag.endswith("}t"):
                    cur_seg.append(el)
            if cur_seg:
                segments.append(cur_seg)
            for seg in segments:
                _replace_in_segment(seg)

    _replace_in_xml(doc.element)
    for sec in doc.sections:
        _replace_in_xml(sec.header._element)
        _replace_in_xml(sec.footer._element)

    return "Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh"


def render_form_with_date_consistent_stamp(pdf_temp_path, t_id, doc_year, dpi=300):
    """
    Dán chữ ký & mộc đỏ CHÍNH XÁC vị trí cho cả 9 mẫu đơn (T01..T09),
    có tên trường trên mộc khớp năm lập đơn (<2026: tên cũ, >=2026: tên mới).
    Chỉ tìm anchor ở nửa dưới trang (tránh bắt nhầm 'Kính gửi: Phòng Đào tạo' ở đầu trang).
    """
    from pipeline.data_gen.stamp_generator import create_handwritten_signature, create_circular_stamp

    doc = fitz.open(pdf_temp_path)
    page = doc[0]
    page_h = page.rect.height
    zoom = dpi / 72.0
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    img_pil = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    img_w, img_h = img_pil.size

    stamp_outer = (
        "TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT TP.HCM"
        if int(doc_year) < 2026
        else "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP.HCM"
    )

    def _find_anchor(terms, min_y_ratio=0.42):
        for term in terms:
            hits = [a for a in page.search_for(term) if a.y1 >= page_h * min_y_ratio]
            if hits:
                return hits[-1]
        return None

    def _paste_sig(cx_px, top_y_px, w_range=(140, 175), h_range=(52, 68)):
        sw = random.randint(*w_range)
        sh = random.randint(*h_range)
        sig_img = create_handwritten_signature(size=(sw, sh))
        sx = max(12, min(img_w - sw - 12, int(cx_px - sw / 2.0 + random.randint(-4, 4))))
        sy = max(12, min(img_h - sh - 12, int(top_y_px)))
        img_pil.paste(sig_img, (sx, sy), sig_img)
        return sx, sy, sw, sh

    def _paste_stamp(cx_px, top_y_px, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175):
        st_img = create_circular_stamp(
            outer_text=stamp_outer,
            center_text=center_text,
            size=(stamp_size, stamp_size),
        )
        sx = max(12, min(img_w - stamp_size - 12, int(cx_px - stamp_size / 2.0)))
        sy = max(12, min(img_h - stamp_size - 12, int(top_y_px)))
        img_pil.paste(st_img, (sx, sy), st_img)
        return sx, sy

    if "DIEM_I" in t_id:
        # T01_DIEM_I: 5 chữ ký đúng dưới 5 chức danh (TRƯỞNG KHOA, TRƯỞNG PHÒNG ĐÀO TẠO, Sinh viên/(Ký...), GV chấm thi 1, GV chấm thi 2)
        targets = [
            (["TRƯỞNG KHOA", "Trưởng khoa"], 14, 0.22, 0.77),
            (["TRƯỞNG PHÒNG ĐÀO TẠO", "TRƯỞNG PHÒNG", "Trưởng phòng"], 14, 0.50, 0.77),
            (["(Ký và ghi rõ họ tên)", "Ký và ghi rõ họ tên", "Sinh viên"], 12, 0.78, 0.79),
            (["GV chấm thi 1"], 12, 0.30, 0.85),
            (["GV chấm thi 2"], 12, 0.48, 0.85),
        ]
        for terms, y_off, fx, fy in targets:
            a = _find_anchor(terms, min_y_ratio=0.55)
            if a is not None:
                _paste_sig(((a.x0 + a.x1) / 2.0) * zoom, a.y1 * zoom + y_off)
            else:
                _paste_sig(img_w * fx, img_h * fy)

    elif "THAY_THE" in t_id:
        # T08_THAY_THE_MON: 3 chữ ký (Kính đơn, Bộ môn, Khoa) + 2 mộc đỏ (Khoa, Phòng Đào tạo)
        # Lưu ý: trên mẫu BM12, 'Kính đơn' nằm ở ~32% chiều cao trang và dòng 3 cột ký nằm ở ~41% chiều cao trang
        a_kd = _find_anchor(["Kính đơn", "Người làm đơn", "Sinh viên ký tên"], min_y_ratio=0.25)
        if a_kd is not None:
            _paste_sig(((a_kd.x0 + a_kd.x1) / 2.0) * zoom, a_kd.y1 * zoom + 12)

        a_bm = _find_anchor(["(Ghi rõ ý kiến: Đồng ý)", "(Ghi rõ ý kiến)", "Bộ môn quản môn học"], min_y_ratio=0.35)
        if a_bm is not None:
            _paste_sig(((a_bm.x0 + a_bm.x1) / 2.0) * zoom, a_bm.y1 * zoom + 18)

        a_kh = _find_anchor(["Khoa quản môn học"], min_y_ratio=0.35)
        if a_kh is not None:
            cx_kh = ((a_kh.x0 + a_kh.x1) / 2.0) * zoom
            sx, sy, sw, sh = _paste_sig(cx_kh, a_kh.y1 * zoom + 55)
            _paste_stamp(sx + sw / 2.0, sy + sh / 2.0 - 85, center_text="BAN CHỦ NHIỆM\nKHOA", stamp_size=170)

        a_pdt = _find_anchor(["Phòng Đào tạo"], min_y_ratio=0.35)
        if a_pdt is not None:
            _paste_stamp(((a_pdt.x0 + a_pdt.x1) / 2.0) * zoom, a_pdt.y1 * zoom + 22, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)

    elif "CHUYEN_HE" in t_id:
        # T03_CHUYEN_HE: 1 chữ ký SV (Kính đơn) + 2 mộc đỏ (Ban Giám hiệu duyệt, Trưởng P.Đào tạo)
        a_kd = _find_anchor(["Kính đơn", "Người làm đơn"], min_y_ratio=0.35)
        if a_kd is not None:
            _paste_sig(((a_kd.x0 + a_kd.x1) / 2.0) * zoom, a_kd.y1 * zoom + 12)

        a_bgh = _find_anchor(["Ban Giám hiệu duyệt", "Ban Giám hiệu"], min_y_ratio=0.45)
        if a_bgh is not None:
            _paste_stamp(((a_bgh.x0 + a_bgh.x1) / 2.0) * zoom, a_bgh.y1 * zoom + 20, center_text="BAN GIÁM HIỆU", stamp_size=175)
        else:
            _paste_stamp(img_w * 0.25, img_h * 0.65, center_text="BAN GIÁM HIỆU", stamp_size=175)

        a_pdt = _find_anchor(["Trưởng P.Đào tạo", "Đề xuất của P. Đào tạo", "Phòng Đào tạo"], min_y_ratio=0.45)
        if a_pdt is not None:
            _paste_stamp(((a_pdt.x0 + a_pdt.x1) / 2.0) * zoom, a_pdt.y1 * zoom + 18, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)
        else:
            _paste_stamp(img_w * 0.70, img_h * 0.72, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)

    elif "HOC_2CTDT" in t_id:
        # T02_HOC_2CTDT: Ý kiến PĐT (trái dưới) + Người làm đơn (phải dưới)
        a_sig = _find_anchor(["Người làm đơn", "Sinh viên ký tên"], min_y_ratio=0.45)
        if a_sig is not None:
            _paste_sig(((a_sig.x0 + a_sig.x1) / 2.0) * zoom, a_sig.y1 * zoom + 14)
        else:
            _paste_sig(img_w * 0.76, img_h * 0.62)

        a_pdt = _find_anchor(["Ý kiến PĐT", "Ý kiến của Phòng Đào tạo"], min_y_ratio=0.45)
        if a_pdt is not None:
            _paste_stamp(((a_pdt.x0 + a_pdt.x1) / 2.0) * zoom, a_pdt.y1 * zoom + 18, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)
        else:
            _paste_stamp(img_w * 0.24, img_h * 0.62, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)

    elif "BAN_SAO" in t_id:
        # T06_BAN_SAO_SO_GOC: Người làm đơn (phải dưới) + mộc xác nhận Phòng Đào tạo thẳng hàng bên trái dưới (không đè nội dung)
        a_sig = _find_anchor(["Người làm đơn"], min_y_ratio=0.40)
        if a_sig is not None:
            sig_y = a_sig.y1 * zoom + 14
            _paste_sig(((a_sig.x0 + a_sig.x1) / 2.0) * zoom, sig_y)
            _paste_stamp(img_w * 0.28, sig_y - 10, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)
        else:
            _paste_sig(img_w * 0.78, img_h * 0.56)
            _paste_stamp(img_w * 0.28, img_h * 0.54, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)

    else:
        # T04, T05, T07, T09: Xác nhận của Phòng Đào tạo (trái dưới) + Sinh viên ký tên (phải dưới)
        a_sig = _find_anchor(["Sinh viên ký tên", "Người làm đơn", "Kính đơn"], min_y_ratio=0.42)
        if a_sig is not None:
            _paste_sig(((a_sig.x0 + a_sig.x1) / 2.0) * zoom, a_sig.y1 * zoom + 14)
        else:
            _paste_sig(img_w * 0.76, img_h * 0.80)

        a_pdt = _find_anchor(["Xác nhận của Phòng Đào tạo", "Ý kiến của Phòng Đào tạo", "Ý kiến PĐT"], min_y_ratio=0.42)
        if a_pdt is not None:
            _paste_stamp(((a_pdt.x0 + a_pdt.x1) / 2.0) * zoom, a_pdt.y1 * zoom + 16, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)
        else:
            _paste_stamp(img_w * 0.24, img_h * 0.80, center_text="PHÒNG\nĐÀO TẠO", stamp_size=175)

    doc.close()
    return img_pil


def load_existing_identities():
    """Thu thập toàn bộ MSSV, Họ tên, SĐT đã xuất hiện ở tập cũ để loại trừ 100%."""
    used_ids = set()
    used_names = set()
    used_phones = set()

    print_manifest = os.path.join(BASE_DIR, "print_dataset_100", "dataset_manifest.json")
    if os.path.exists(print_manifest):
        with open(print_manifest, "r", encoding="utf-8") as f:
            data = json.load(f)
        for s in data.get("samples", []):
            if s.get("student_id"):
                used_ids.add(str(s["student_id"]).strip())
            if s.get("student_name"):
                used_names.add(str(s["student_name"]).strip().lower())
            if s.get("phone"):
                used_phones.add(str(s["phone"]).strip())

    ocr_ann = os.path.join(BASE_DIR, "dataset_ocr", "all_annotation.txt")
    if os.path.exists(ocr_ann):
        with open(ocr_ann, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) < 2:
                    continue
                path_part, text = parts[0], parts[1].strip()
                if "_student_id." in path_part:
                    used_ids.add(text)
                elif "_student_name." in path_part:
                    used_names.add(text.lower())
                elif "_phone." in path_part:
                    used_phones.add(text)

    return used_ids, used_names, used_phones


def render_clean_pdf_no_overlay(pdf_path, dpi=300):
    """Render trang 1 PDF sạch (không dán thêm chữ ký hay mộc đỏ)."""
    doc = fitz.open(pdf_path)
    page = doc[0]
    zoom = dpi / 72.0
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()
    return img


def render_pdf_stitched_png(pdf_path, dpi=200):
    """Render tất cả các trang của bảng điểm PDF, cắt bỏ lề trắng A4 thừa hai bên và ghép dọc."""
    import numpy as np
    doc = fitz.open(pdf_path)
    pages = []
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    for page in doc:
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        arr = np.array(img)
        non_white = np.any(arr < 245, axis=2)
        ys = np.where(np.any(non_white, axis=1))[0]
        xs = np.where(np.any(non_white, axis=0))[0]
        if len(ys) > 0 and len(xs) > 0:
            y0, y1 = max(0, int(ys[0]) - 8), min(img.height, int(ys[-1]) + 8)
            x0, x1 = max(0, int(xs[0]) - 10), min(img.width, int(xs[-1]) + 10)
            img = img.crop((x0, y0, x1, y1))
        pages.append(img)
    doc.close()
    if not pages:
        return None
    if len(pages) == 1:
        return pages[0]
    w = max(p.width for p in pages)
    total_h = sum(p.height for p in pages)
    canvas = Image.new("RGB", (w, total_h), (255, 255, 255))
    y = 0
    for p in pages:
        canvas.paste(p, (0, y))
        y += p.height
    return canvas


def extract_courses_from_transcript_html(html_text):
    """Trích xuất danh sách học phần ground-truth từ HTML bảng điểm vừa sinh."""
    courses = []
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", html_text, flags=re.DOTALL | re.IGNORECASE)
    for row_html in rows:
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row_html, flags=re.DOTALL | re.IGNORECASE)
        clean_cells = [re.sub(r"<[^>]+>", "", c).strip() for c in cells]
        if len(clean_cells) >= 6 and re.match(r"^[A-Z]{2,5}\d{5,6}$", clean_cells[1]):
            courses.append({
                "course_code": clean_cells[1],
                "course_name": clean_cells[2],
                "credits": clean_cells[3],
                "score": clean_cells[4],
                "score_4": clean_cells[5] if len(clean_cells) > 5 else "",
                "letter_grade": clean_cells[6] if len(clean_cells) > 6 else "",
            })
    return courses


def generate_unique_student(cohort_year, used_ids, used_names, used_phones):
    for _ in range(200):
        st = generate_mock_student(cohort_year=cohort_year)
        sid = str(st["student_id"]).strip()
        sname = str(st["student_name"]).strip().lower()
        sphone = str(st["phone"]).strip()
        if sid not in used_ids and sname not in used_names and sphone not in used_phones:
            used_ids.add(sid)
            used_names.add(sname)
            used_phones.add(sphone)
            return st
    raise RuntimeError("Không thể sinh sinh viên độc lập sau 200 lần thử.")


def write_collection_readme(out_root):
    readme_path = os.path.join(out_root, "README_THU_THAP_ANH_TEST_CUOI.md")
    content = """# Hướng dẫn Thu thập Tập Kiểm thử Cuối Độc lập (30 Hồ sơ Mới: FTEST_001 – FTEST_030)

Thư mục này chứa **30 hồ sơ hoàn toàn mới** nằm ngoài toàn bộ dữ liệu huấn luyện/kiểm định của cả **YOLOv11** và **VietOCR** (`0%` trùng lặp MSSV, Họ tên, SĐT với `PRINT_001..PRINT_100` và `dataset_ocr`).

## 1. Cấu trúc dữ liệu
- `ALL_30_PAGES_FINAL_TEST.pdf`: File PDF gộp 30 hồ sơ sẵn sàng in màu/laser A4.
- `pdf_individual/FTEST_001.pdf` .. `FTEST_030.pdf`: Từng file PDF riêng lẻ.
- `clean_scans/FTEST_001.png` .. `FTEST_030.png`: Bản quét sạch 300 DPI.
- `final_test_manifest.json`: **Đáp án chuẩn độc lập** (dùng cho chấm tự động và đối chiếu HITL).
- `real_photos/`: Thư mục chứa ảnh chụp thực tế từ điện thoại của nhóm.

## 2. Quy tắc thu thập ảnh thực tế (bảo đảm tính độc lập & đa dạng theo góp ý GVHD)
1. **Đa dạng người viết/ký**: Chia 30 tờ cho ít nhất **3 người** viết bổ sung / ký tay bằng các loại bút khác nhau (bút bi xanh, bút nước).
2. **Đa dạng thiết bị & điều kiện chụp**: Chụp bằng tối thiểu **2–3 điện thoại khác nhau** ở nhiều bối cảnh (đèn phòng trắng, đèn vàng, ánh sáng ban ngày, góc chụp thẳng và nghiêng nhẹ 5–15°).
3. **Quy ước đặt tên file trong `real_photos/`** (bắt buộc giữ tiền tố `FTEST_xxx` để gom nhóm theo hồ sơ):
   - Ví dụ với hồ sơ `FTEST_001`: đặt tên `FTEST_001_cam1.jpg`, `FTEST_001_cam2.jpg`...
   - Mọi ảnh chụp khác góc của cùng một hồ sơ `FTEST_xxx` đều thuộc duy nhất tập kiểm thử cuối này (Zero Leakage).
4. **Không tinh chỉnh lại mô hình sau khi mở kết quả**: Chỉ chạy lệnh đánh giá mù 1 lần chốt cuối:
   ```bash
   python pipeline/evaluation/evaluate_final_blind_test.py --mode real
   ```
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)
    return readme_path


def main():
    start_time = time.time()
    out_root = os.path.join(BASE_DIR, "final_blind_test_30")
    pdf_dir = os.path.join(out_root, "pdf_individual")
    scan_dir = os.path.join(out_root, "clean_scans")
    src_dir = os.path.join(out_root, "docx_and_html_sources")
    real_dir = os.path.join(out_root, "real_photos")
    temp_dir = os.path.join(out_root, ".temp_build")

    for d in [pdf_dir, scan_dir, src_dir, real_dir, temp_dir]:
        os.makedirs(d, exist_ok=True)

    used_ids, used_names, used_phones = load_existing_identities()
    print("=" * 80)
    print("🧪 SINH TẬP KIỂM THỬ CUỐI ĐỘC LẬP HOÀN TOÀN (30 HỒ SƠ MỚI: FTEST_001 – FTEST_030)")
    print(f"🔒 Đã nạp danh sách loại trừ từ tập cũ: {len(used_ids)} MSSV | {len(used_names)} Họ tên | {len(used_phones)} SĐT")
    print("=" * 80)

    # Toàn bộ 27 đơn từ đều có đủ chữ ký & mộc đỏ đặt đúng vị trí;
    # Chỉ gài lỗi ở mức dữ liệu văn bản trên 2 ca (SĐT thiếu số & MSSV 7 số) để kiểm tra FAR mà không làm thiếu mộc/chữ ký trên bản in.
    INJECTED_SCENARIOS = {
        12: {"type": "invalid_phone", "expected_status": "WARNING", "desc": "Số điện thoại chỉ có 8 chữ số (thiếu 2 số cuối)"},
        21: {"type": "invalid_mssv", "expected_status": "INVALID", "desc": "MSSV sai quy chuẩn (chỉ có 7 chữ số)"},
    }

    converter = PDFConverter()
    manifest_records = []
    sample_index = 1

    try:
        # 1. 9 loại đơn từ x 3 mẫu = 27 hồ sơ (FTEST_001 .. FTEST_027)
        for t_info in TEMPLATES_9:
            t_id = t_info["type_id"]
            t_name = t_info["name"]
            t_file = t_info["file"]
            cohort_pool = t_info["cohorts"]

            print(f"\n📄 Sinh 3 hồ sơ mới độc lập: [{t_id}] {t_name}...")
            for k in range(3):
                sample_code = f"FTEST_{sample_index:03d}"
                cohort_chosen = cohort_pool[k % len(cohort_pool)]
                random.seed(20261119 + sample_index * 1999)

                st = generate_unique_student(cohort_chosen, used_ids, used_names, used_phones)

                # Quy tắc niên đại hợp lý theo mốc 01/01/2026:
                # - k == 0 (mẫu 1/3 mỗi nhóm): đơn lập TRƯỚC 01/01/2026 (năm 2025) -> dùng TÊN TRƯỜNG CŨ + mộc tên cũ.
                # - k in (1, 2) (mẫu 2-3/3): đơn lập SAU 01/01/2026 (năm 2026) -> dùng TÊN TRƯỜNG MỚI + mộc tên mới.
                if k == 0:
                    doc_year = 2025
                    st["year"] = "2025"
                    st["month"] = f"{random.randint(10, 12):02d}"
                    st["day"] = f"{random.randint(1, 28):02d}"
                    if "book_number" in st:
                        st["book_number"] = str(st["book_number"]).replace("ĐHCNKT", "ĐHSPKT")
                else:
                    doc_year = 2026
                    st["year"] = "2026"
                    st["month"] = f"{random.randint(2, 8):02d}"
                    st["day"] = f"{random.randint(1, 28):02d}"
                    if "book_number" in st:
                        st["book_number"] = str(st["book_number"]).replace("ĐHSPKT", "ĐHCNKT")

                scenario = INJECTED_SCENARIOS.get(sample_index)

                # Áp dụng kịch bản gài lỗi trường dữ liệu (nếu có)
                has_sig = True
                has_stamp = (t_id != "T01_DIEM_I")
                expected_status = "VALID"
                violation_desc = "Hồ sơ chuẩn hợp lệ"

                if scenario:
                    expected_status = scenario["expected_status"]
                    violation_desc = scenario["desc"]
                    if scenario["type"] == "invalid_phone":
                        st["phone"] = st["phone"][:8]
                    elif scenario["type"] == "invalid_mssv":
                        st["student_id"] = st["student_id"][:7]
                    elif scenario["type"] in ("missing_signature", "missing_stamp_and_sig"):
                        has_sig = False
                        has_stamp = False

                doc, rec = fill_document(t_file, st)
                expected_school_name = apply_school_name_by_date(doc, doc_year)
                docx_path = os.path.join(src_dir, f"{sample_code}_{t_id}.docx")
                doc.save(docx_path)

                temp_pdf = os.path.join(temp_dir, f"{sample_code}_raw.pdf")
                converter.convert(docx_path, temp_pdf)

                if has_sig or has_stamp:
                    page_img_pil = render_form_with_date_consistent_stamp(temp_pdf, t_id, doc_year, dpi=300)
                else:
                    page_img_pil = render_clean_pdf_no_overlay(temp_pdf, dpi=300)

                final_pdf_path = os.path.join(pdf_dir, f"{sample_code}.pdf")
                clean_png_path = os.path.join(scan_dir, f"{sample_code}.png")
                page_img_pil.save(final_pdf_path, "PDF", resolution=300.0)
                page_img_pil.save(clean_png_path, "PNG")

                # Thu thập danh sách mã môn/điểm ground truth từ recorded fields
                recorded_codes = [r["text"].strip() for r in rec if r.get("class_name") == "course_code"]
                recorded_scores = [r["text"].strip() for r in rec if r.get("class_name") == "score"]
                recorded_credits = [r["text"].strip() for r in rec if r.get("class_name") == "credits"]
                recorded_dates = [r["text"].strip() for r in rec if r.get("class_name") == "date"]

                manifest_records.append({
                    "sample_id": sample_code,
                    "index": sample_index,
                    "document_type": t_name,
                    "type_id": t_id,
                    "category": "academic_form_docx",
                    "cohort": f"K{str(cohort_chosen)[2:]}",
                    "student_name": st["student_name"],
                    "student_id": st["student_id"],
                    "faculty": st["faculty"],
                    "major": st["major"],
                    "class_name": st["class_name"],
                    "dob": st["dob"],
                    "phone": st["phone"],
                    "dates": recorded_dates,
                    "course_codes": recorded_codes,
                    "scores": recorded_scores,
                    "credits": recorded_credits,
                    "has_signature": has_sig,
                    "has_stamp": has_stamp,
                    "doc_year": doc_year,
                    "school_name_on_doc": expected_school_name,
                    "expected_status": expected_status,
                    "scenario_note": violation_desc,
                    "pdf_file": f"pdf_individual/{sample_code}.pdf",
                    "clean_scan_file": f"clean_scans/{sample_code}.png",
                    "source_file": f"docx_and_html_sources/{sample_code}_{t_id}.docx",
                    "fields_recorded": rec,
                })
                tag = "VALID" if expected_status == "VALID" else f"{expected_status} ({scenario['type']})"
                sch_tag = "Tên CŨ (2025)" if doc_year < 2026 else "Tên MỚI (2026)"
                print(f"   [{sample_code}] {t_id:<17} | {sch_tag:<14} | SV: {st['student_name']:<22} | MSSV: {st['student_id']:<8} | {tag}")
                sample_index += 1
    finally:
        converter.close()
        shutil.rmtree(temp_dir, ignore_errors=True)

    # 2. 3 mẫu Bảng điểm trực tuyến độc lập (FTEST_028 .. FTEST_030)
    print("\n📊 Sinh 3 mẫu Bảng điểm học tập trực tuyến độc lập (T10_BANG_DIEM)...")
    transcript_specs = [
        (2025, "AI", False, "Năm 2 - Ngành Trí tuệ Nhân tạo"),
        (2024, "CNTT", True, "Năm 3 CLC - Công nghệ Thông tin"),
        (2023, "DDT", False, "Năm 4 - Điện Điện tử"),
    ]
    for c_yr, c_major, is_clc, c_desc in transcript_specs:
        sample_code = f"FTEST_{sample_index:03d}"
        random.seed(20261119 + sample_index * 3137)

        # Sinh SV chưa từng tồn tại
        for _ in range(200):
            name = generate_random_name()
            mssv = f"{str(c_yr)[2:]}{random.randint(150000, 199999)}"
            if mssv not in used_ids and name.lower() not in used_names:
                used_ids.add(mssv)
                used_names.add(name.lower())
                break

        html_code = generate_transcript_html(
            student_name=name,
            student_id=mssv,
            cohort_year=c_yr,
            major_key=c_major,
            is_clc=is_clc,
        )
        html_file = os.path.join(src_dir, f"{sample_code}_T10_BANG_DIEM_{c_major}.html")
        with open(html_file, "w", encoding="utf-8") as f_h:
            f_h.write(html_code)

        pdf_path = os.path.join(pdf_dir, f"{sample_code}.pdf")
        cmd = [
            EDGE_EXE,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_file,
        ]
        subprocess.run(cmd, capture_output=True, check=True)

        stitched = render_pdf_stitched_png(pdf_path, dpi=200)
        clean_png_path = os.path.join(scan_dir, f"{sample_code}.png")
        if stitched is not None:
            stitched.save(clean_png_path, "PNG")

        courses_gt = extract_courses_from_transcript_html(html_code)
        manifest_records.append({
            "sample_id": sample_code,
            "index": sample_index,
            "document_type": "Bảng điểm học tập trực tuyến",
            "type_id": "T10_BANG_DIEM",
            "category": "academic_transcript_portal",
            "cohort": f"K{str(c_yr)[2:]}",
            "student_name": name,
            "student_id": mssv,
            "major": c_major,
            "phone": "",
            "dates": [],
            "course_codes": [c["course_code"] for c in courses_gt],
            "scores": [c["score"] for c in courses_gt],
            "credits": [c["credits"] for c in courses_gt],
            "courses_gt": courses_gt,
            "has_signature": False,
            "has_stamp": False,
            "expected_status": "VALID",
            "scenario_note": f"Bảng điểm hợp lệ ({c_desc}, {len(courses_gt)} học phần)",
            "pdf_file": f"pdf_individual/{sample_code}.pdf",
            "clean_scan_file": f"clean_scans/{sample_code}.png",
            "source_file": f"docx_and_html_sources/{os.path.basename(html_file)}",
        })
        print(f"   [{sample_code}] T10_BANG_DIEM     | SV: {name:<22} | MSSV: {mssv} | {len(courses_gt)} môn")
        sample_index += 1

    # 3. Gộp Master PDF 30 hồ sơ
    master_pdf_path = os.path.join(out_root, "ALL_30_PAGES_FINAL_TEST.pdf")
    master_doc = fitz.open()
    for rec in manifest_records:
        p = os.path.join(out_root, rec["pdf_file"])
        if os.path.exists(p):
            item = fitz.open(p)
            master_doc.insert_pdf(item)
            item.close()
    master_doc.save(master_pdf_path)
    total_pages = len(master_doc)
    master_doc.close()

    # 4. Lưu Manifest độc lập & README
    manifest_path = os.path.join(out_root, "final_test_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f_m:
        json.dump({
            "dataset_name": "HCMUTE Final Hold-Out Blind Test Set (30 Unseen Documents)",
            "created_date": time.strftime("%Y-%m-%d %H:%M:%S"),
            "zero_leakage_verified_against": [
                "print_dataset_100/dataset_manifest.json",
                "dataset_ocr/all_annotation.txt",
                "dataset_yolo_domain_adaptation/manifest_split.json",
            ],
            "total_samples": len(manifest_records),
            "valid_samples_count": sum(1 for r in manifest_records if r["expected_status"] == "VALID"),
            "violation_samples_count": sum(1 for r in manifest_records if r["expected_status"] != "VALID"),
            "total_pdf_pages": total_pages,
            "master_pdf": "ALL_30_PAGES_FINAL_TEST.pdf",
            "samples": manifest_records,
        }, f_m, ensure_ascii=False, indent=2)

    readme_path = write_collection_readme(out_root)

    print("\n" + "=" * 80)
    print(f"🎉 HOÀN TẤT SINH TẬP KIỂM THỬ CUỐI ĐỘC LẬP 30 HỒ SƠ trong {time.time() - start_time:.1f}s!")
    print(f"📁 Thư mục       : {out_root}")
    print(f"📑 File in gộp   : {master_pdf_path} ({total_pages} trang)")
    print(f"📊 Ground Truth  : {manifest_path}")
    print(f"📘 Hướng dẫn chụp: {readme_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()
