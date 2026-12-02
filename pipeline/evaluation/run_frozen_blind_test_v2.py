# -*- coding: utf-8 -*-
"""
Strictly Blind Hold-Out Generator & One-Shot Evaluator (Frozen Pipeline v2).
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)

Quy trình kiểm thử mù chuẩn phương pháp luận (sau khi đóng băng 100% code pipeline):
1. Sinh 30 hồ sơ hoàn toàn mới (BTEST_001 .. BTEST_030, seed mới 20261123) vào thư mục độc lập
   `final_blind_test_30_frozen_v2/`, loại trừ 100% MSSV / Họ tên / SĐT đã từng xuất hiện ở:
   - print_dataset_100 (Train/Val)
   - dataset_ocr (VietOCR Train/Val)
   - final_blind_test_30 (Tập Real-Paper Dev / Error-Analysis trước đó)
2. Xuất 2 biến thể dữ liệu không cần in giấy:
   - `clean_scans/`     : Born-Digital / Clean Blind Hold-Out (PDF/HTML xuất trực tiếp)
   - `simulated_scans/` : Simulated-Scan Blind Hold-Out (mô phỏng nhiễu quét máy scan / app scan nhẹ:
                          nghiêng +-1.2 độ, nhiễu hạt nhẹ, biến thiên sáng tối nhẹ, nén JPEG Q82)
3. Chạy đánh giá ĐÚNG 1 LẦN DUY NHẤT trên pipeline đang đóng băng (không sửa code sau khi chạy),
   xuất báo cáo CSV độc lập cho cả 2 chế độ:
   - final_blind_test_frozen_clean_{per_doc,field_accuracy,failure_cases}.csv
   - final_blind_test_frozen_simscan_{per_doc,field_accuracy,failure_cases}.csv
"""

import os
import re
import sys
import json
import time
import glob
import random
import shutil
import subprocess
import unicodedata
import cv2
import numpy as np
import pandas as pd
import torch
from PIL import Image

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

_yolo_cfg_dir = os.path.join(BASE_DIR, ".temp", "ultralytics")
os.makedirs(_yolo_cfg_dir, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", _yolo_cfg_dir)

from pipeline.core.mock_data import generate_random_name
from pipeline.data_gen.docx_filler import fill_document
from pipeline.data_gen.pdf_converter import PDFConverter
from pipeline.data_gen.transcript_generator import generate_transcript_html, EDGE_EXE
from pipeline.data_gen.generate_print_dataset_100 import TEMPLATES_9
from pipeline.data_gen.generate_final_blind_test_30 import (
    apply_school_name_by_date,
    render_form_with_date_consistent_stamp,
    render_clean_pdf_no_overlay,
    render_pdf_stitched_png,
    extract_courses_from_transcript_html,
    load_existing_identities,
    generate_unique_student,
)
from pipeline.core.inference_engine import (
    DocumentLayoutAndOCR,
    DEFAULT_YOLO_WEIGHTS,
    DEFAULT_OCR_WEIGHTS,
)

ARTIFACT_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
DEMO_ARTIFACT_DIR = os.path.join(
    BASE_DIR, "HCMUTE_DocAI_Demo_Package", "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2"
)

SEED_BASE = 20261123
OUT_ROOT = os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2")


def _norm_text(val):
    if val is None:
        return ""
    s = unicodedata.normalize("NFC", str(val)).strip().lower()
    return re.sub(r"\s+", " ", s)


def _norm_digits(val):
    return re.sub(r"\D+", "", str(val or ""))


def _norm_score(val):
    s = str(val or "").strip().replace(",", ".")
    m = re.search(r"\d+(?:\.\d+)?", s)
    if not m:
        return ""
    try:
        return f"{float(m.group(0)):.1f}"
    except Exception:
        return m.group(0)


def apply_simulated_scan_degradation(img_pil, rng_seed):
    """
    Mô phỏng nhiễu quét nhẹ từ máy scan văn phòng / app scan chuẩn:
    - Xoay lệch nhẹ [-1.2, +1.2] độ (nền trắng)
    - Giảm nhẹ độ tương phản & dịch sáng nhẹ (alpha 0.94..1.02, beta -8..+4)
    - Làm mờ quang học nhẹ (blend 25% GaussianBlur 3x3)
    - Nhiễu hạt giấy Gaussian nhẹ (sigma = 3.5)
    Lưu dưới dạng JPEG quality 82 (khác sạch lossless PNG).
    """
    rng = np.random.RandomState(rng_seed)
    arr = np.array(img_pil.convert("RGB"))
    h, w = arr.shape[:2]

    # 1. Xoay nhẹ (chỉ xoay đơn 1 trang; bảng điểm ghép dài chỉ xoay rất nhẹ +-0.4 độ để giữ khung trang)
    max_ang = 0.4 if h > int(w * 2.2) else 1.2
    angle = float(rng.uniform(-max_ang, max_ang))
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle, 1.0)
    warped = cv2.warpAffine(
        arr, M, (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(252, 252, 252),
    )

    # 2. Biến thiên sáng/tương phản nhẹ + mờ quang học nhẹ
    alpha = float(rng.uniform(0.94, 1.02))
    beta = float(rng.uniform(-8.0, 4.0))
    blurred = cv2.GaussianBlur(warped, (3, 3), 0)
    mixed = cv2.addWeighted(warped, 0.78, blurred, 0.22, 0)
    toned = np.clip(mixed.astype(np.float32) * alpha + beta, 0, 255)

    # 3. Nhiễu hạt giấy nhẹ
    noise = rng.normal(0.0, 3.5, toned.shape).astype(np.float32)
    out = np.clip(toned + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(out)


def load_all_prior_identities():
    used_ids, used_names, used_phones = load_existing_identities()
    prior_blind = os.path.join(BASE_DIR, "final_blind_test_30", "final_test_manifest.json")
    if os.path.exists(prior_blind):
        with open(prior_blind, "r", encoding="utf-8") as f:
            data = json.load(f)
        for s in data.get("samples", []):
            if s.get("student_id"):
                used_ids.add(str(s["student_id"]).strip())
            if s.get("student_name"):
                used_names.add(str(s["student_name"]).strip().lower())
            if s.get("phone"):
                used_phones.add(str(s["phone"]).strip())
    return used_ids, used_names, used_phones


def generate_frozen_blind_dataset():
    t0 = time.time()
    pdf_dir = os.path.join(OUT_ROOT, "pdf_individual")
    clean_dir = os.path.join(OUT_ROOT, "clean_scans")
    sim_dir = os.path.join(OUT_ROOT, "simulated_scans")
    src_dir = os.path.join(OUT_ROOT, "docx_and_html_sources")
    temp_dir = os.path.join(OUT_ROOT, ".temp_build")

    if os.path.exists(OUT_ROOT):
        shutil.rmtree(OUT_ROOT, ignore_errors=True)
    for d in [pdf_dir, clean_dir, sim_dir, src_dir, temp_dir]:
        os.makedirs(d, exist_ok=True)

    used_ids, used_names, used_phones = load_all_prior_identities()
    print("=" * 84)
    print("🧪 SINH TẬP BLIND HOLD-OUT MỚI ĐỘC LẬP (BTEST_001 – BTEST_030 | SEED 20261123)")
    print(f"🔒 Loại trừ 100% tập cũ + Dev thực địa: {len(used_ids)} MSSV | {len(used_names)} Họ tên | {len(used_phones)} SĐT")
    print("=" * 84)

    # Kịch bản gài lỗi quy chế độc lập (khác vị trí ca lỗi so với bộ cũ: 11 và 20)
    INJECTED_SCENARIOS = {
        11: {"type": "invalid_phone", "expected_status": "WARNING", "desc": "Số điện thoại chỉ có 8 chữ số (thiếu 2 số cuối)"},
        20: {"type": "invalid_mssv", "expected_status": "INVALID", "desc": "MSSV sai quy chuẩn (chỉ có 7 chữ số)"},
    }

    converter = PDFConverter()
    manifest_records = []
    sample_index = 1

    try:
        for t_info in TEMPLATES_9:
            t_id = t_info["type_id"]
            t_name = t_info["name"]
            t_file = t_info["file"]
            cohort_pool = t_info["cohorts"]

            for k in range(3):
                sample_code = f"BTEST_{sample_index:03d}"
                cohort_chosen = cohort_pool[(k + 1) % len(cohort_pool)]
                random.seed(SEED_BASE + sample_index * 2311)

                st = generate_unique_student(cohort_chosen, used_ids, used_names, used_phones)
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
                clean_png_path = os.path.join(clean_dir, f"{sample_code}.png")
                sim_jpg_path = os.path.join(sim_dir, f"{sample_code}.jpg")
                page_img_pil.save(final_pdf_path, "PDF", resolution=300.0)
                page_img_pil.save(clean_png_path, "PNG")
                sim_pil = apply_simulated_scan_degradation(page_img_pil, SEED_BASE + sample_index * 97)
                sim_pil.save(sim_jpg_path, "JPEG", quality=82)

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
                    "clean_scan_file": f"clean_scans/{sample_code}.png",
                    "simulated_scan_file": f"simulated_scans/{sample_code}.jpg",
                })
                print(f"   [{sample_code}] {t_id:<17} | SV: {st['student_name']:<22} | MSSV: {st['student_id']:<8} | {expected_status}")
                sample_index += 1
    finally:
        converter.close()
        shutil.rmtree(temp_dir, ignore_errors=True)

    # 3 mẫu Bảng điểm độc lập (BTEST_028 .. BTEST_030)
    transcript_specs = [
        (2025, "CNTT", False, "Năm 2 - Công nghệ Thông tin"),
        (2024, "AI", True, "Năm 3 CLC - Trí tuệ Nhân tạo"),
        (2023, "DDT", True, "Năm 4 CLC - Điện Điện tử"),
    ]
    for c_yr, c_major, is_clc, c_desc in transcript_specs:
        sample_code = f"BTEST_{sample_index:03d}"
        random.seed(SEED_BASE + sample_index * 3571)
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
        subprocess.run(
            [
                EDGE_EXE,
                "--headless=new",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                html_file,
            ],
            capture_output=True,
            check=True,
        )

        stitched = render_pdf_stitched_png(pdf_path, dpi=200)
        clean_png_path = os.path.join(clean_dir, f"{sample_code}.png")
        sim_jpg_path = os.path.join(sim_dir, f"{sample_code}.jpg")
        if stitched is not None:
            stitched.save(clean_png_path, "PNG")
            sim_pil = apply_simulated_scan_degradation(stitched, SEED_BASE + sample_index * 97)
            sim_pil.save(sim_jpg_path, "JPEG", quality=82)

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
            "phone": "",
            "dates": [],
            "course_codes": [c["course_code"] for c in courses_gt],
            "scores": [c["score"] for c in courses_gt],
            "credits": [c["credits"] for c in courses_gt],
            "has_signature": False,
            "has_stamp": False,
            "expected_status": "VALID",
            "scenario_note": f"Bảng điểm hợp lệ ({c_desc}, {len(courses_gt)} học phần)",
            "clean_scan_file": f"clean_scans/{sample_code}.png",
            "simulated_scan_file": f"simulated_scans/{sample_code}.jpg",
        })
        print(f"   [{sample_code}] T10_BANG_DIEM     | SV: {name:<22} | MSSV: {mssv} | {len(courses_gt)} môn")
        sample_index += 1

    manifest_path = os.path.join(OUT_ROOT, "final_test_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f_m:
        json.dump(
            {
                "dataset_name": "HCMUTE Strictly Blind Hold-Out v2 (Frozen Pipeline, 30 Unseen Documents)",
                "seed": SEED_BASE,
                "created_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                "zero_leakage_verified_against": [
                    "print_dataset_100/dataset_manifest.json",
                    "dataset_ocr/all_annotation.txt",
                    "final_blind_test_30/final_test_manifest.json",
                ],
                "total_samples": len(manifest_records),
                "samples": manifest_records,
            },
            f_m,
            ensure_ascii=False,
            indent=2,
        )
    print(f"✅ Hoàn tất sinh 30 hồ sơ mới trong {time.time() - t0:.1f}s -> {OUT_ROOT}\n")
    return manifest_path


def evaluate_once(engine, manifest_path, img_subdir, tag_name):
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    samples_by_id = {s["sample_id"]: s for s in manifest["samples"]}

    img_dir = os.path.join(OUT_ROOT, img_subdir)
    image_files = sorted(
        glob.glob(os.path.join(img_dir, "*.png"))
        + glob.glob(os.path.join(img_dir, "*.jpg"))
        + glob.glob(os.path.join(img_dir, "*.jpeg"))
    )

    print("=" * 84)
    print(f"🧪 ĐÁNH GIÁ MÙ 1 LẦN DUY NHẤT (FROZEN PIPELINE | {tag_name.upper()} | N={len(image_files)})")
    print("=" * 84)

    field_stats = {
        "student_id": {"label": "Mã số sinh viên (MSSV)", "correct": 0, "total": 0},
        "student_name": {"label": "Họ và tên sinh viên", "correct": 0, "total": 0},
        "phone": {"label": "Số điện thoại liên hệ", "correct": 0, "total": 0},
        "course_code": {"label": "Mã học phần (bảng điểm / bảng môn)", "correct": 0, "total": 0},
        "score": {"label": "Điểm số học phần (thang 10)", "correct": 0, "total": 0},
        "credits": {"label": "Số tín chỉ học phần", "correct": 0, "total": 0},
        "signature": {"label": "Dấu hiệu nét mực chữ ký (Presence)", "correct": 0, "total": 0},
        "stamp": {"label": "Dấu hiệu con dấu mộc đỏ (Presence)", "correct": 0, "total": 0},
    }

    per_doc_rows = []
    failure_rows = []
    violation_total = 0
    false_accept_count = 0
    valid_total = 0
    false_reject_count = 0
    exact_verdict_matches = 0
    fail_idx = 0

    for idx, img_path in enumerate(image_files, 1):
        fname = os.path.basename(img_path)
        m_id = re.search(r"(BTEST_\d{3})", fname, flags=re.IGNORECASE)
        sid = m_id.group(1).upper() if m_id else None
        gt = samples_by_id.get(sid)
        if not gt:
            continue

        t0 = time.perf_counter()
        res = engine.process_document(img_path, validate=True)
        elapsed_s = time.perf_counter() - t0

        ent = res.get("entities", {}) or {}
        ver = res.get("verification", {}) or {}
        courses_pred = res.get("courses_table", []) or []
        report = res.get("validation", {}) or {}

        actual_status = report.get("status", "UNKNOWN")
        expected_status = gt.get("expected_status", "VALID")
        needs_review = bool(report.get("needs_manual_review", False))
        pred_form = report.get("form_type", "UNKNOWN")

        gt_sid = _norm_digits(gt.get("student_id", ""))
        pred_sid = _norm_digits(ent.get("student_id", ""))
        sid_ok = None
        if gt_sid:
            field_stats["student_id"]["total"] += 1
            sid_ok = (gt_sid == pred_sid)
            if sid_ok:
                field_stats["student_id"]["correct"] += 1

        gt_name = _norm_text(gt.get("student_name", ""))
        pred_name = _norm_text(ent.get("student_name", ""))
        name_ok = None
        if gt_name:
            field_stats["student_name"]["total"] += 1
            name_ok = (gt_name == pred_name)
            if name_ok:
                field_stats["student_name"]["correct"] += 1

        gt_phone = _norm_digits(gt.get("phone", ""))
        pred_phone = _norm_digits(ent.get("phone", ""))
        phone_ok = None
        if gt_phone:
            field_stats["phone"]["total"] += 1
            phone_ok = (gt_phone == pred_phone)
            if phone_ok:
                field_stats["phone"]["correct"] += 1

        gt_codes = [c.strip().upper() for c in gt.get("course_codes", []) if c and str(c).strip()]
        pred_codes = [str(c.get("course_code", "")).strip().upper() for c in courses_pred if c.get("course_code")]
        code_hits = 0
        if gt_codes:
            pool = pred_codes.copy()
            for gc in gt_codes:
                field_stats["course_code"]["total"] += 1
                if gc in pool:
                    field_stats["course_code"]["correct"] += 1
                    pool.remove(gc)
                    code_hits += 1

        gt_scores = [_norm_score(s) for s in gt.get("scores", []) if _norm_score(s)]
        pred_scores = [_norm_score(c.get("score", "")) for c in courses_pred if _norm_score(c.get("score", ""))]
        score_hits = 0
        if gt_scores:
            pool = pred_scores.copy()
            for gs in gt_scores:
                field_stats["score"]["total"] += 1
                if gs in pool:
                    field_stats["score"]["correct"] += 1
                    pool.remove(gs)
                    score_hits += 1

        gt_creds = [_norm_digits(cr) for cr in gt.get("credits", []) if _norm_digits(cr)]
        pred_creds = [_norm_digits(c.get("credits", "")) for c in courses_pred if _norm_digits(c.get("credits", ""))]
        if gt_creds:
            pool = pred_creds.copy()
            for gcr in gt_creds:
                field_stats["credits"]["total"] += 1
                if gcr in pool:
                    field_stats["credits"]["correct"] += 1
                    pool.remove(gcr)

        sig_ok = None
        stamp_ok = None
        if gt.get("type_id") != "T10_BANG_DIEM":
            field_stats["signature"]["total"] += 1
            sig_ok = (bool(ver.get("has_signature")) == bool(gt.get("has_signature")))
            if sig_ok:
                field_stats["signature"]["correct"] += 1
            field_stats["stamp"]["total"] += 1
            stamp_ok = (bool(ver.get("has_stamp")) == bool(gt.get("has_stamp")))
            if stamp_ok:
                field_stats["stamp"]["correct"] += 1

        if expected_status == "VALID":
            valid_total += 1
            if actual_status != "VALID":
                false_reject_count += 1
        else:
            violation_total += 1
            if actual_status == "VALID":
                false_accept_count += 1

        verdict_ok = (actual_status == expected_status) or (
            expected_status in ("INVALID", "WARNING") and actual_status in ("INVALID", "WARNING")
        )
        if verdict_ok:
            exact_verdict_matches += 1

        err_fields = []
        if sid_ok is False:
            err_fields.append(f"MSSV(AI='{ent.get('student_id','')}' vs GT='{gt.get('student_id','')}')")
        if name_ok is False:
            err_fields.append(f"HoTen(AI='{ent.get('student_name','')}' vs GT='{gt.get('student_name','')}')")
        if phone_ok is False:
            err_fields.append(f"SDT(AI='{ent.get('phone','')}' vs GT='{gt.get('phone','')}')")
        if sig_ok is False:
            err_fields.append(f"ChuKy(AI={ver.get('has_signature')} vs GT={gt.get('has_signature')})")
        if stamp_ok is False:
            err_fields.append(f"MocDo(AI={ver.get('has_stamp')} vs GT={gt.get('has_stamp')})")
        if gt_codes and code_hits < len(gt_codes):
            err_fields.append(f"MaMon({code_hits}/{len(gt_codes)})")
        if gt_scores and score_hits < len(gt_scores):
            err_fields.append(f"Diem({score_hits}/{len(gt_scores)})")

        if (not verdict_ok) or err_fields:
            fail_idx += 1
            rule_msgs = " | ".join(
                f"[{r.get('rule_id')}] {r.get('message')}"
                for r in report.get("violations", [])
            )
            failure_rows.append({
                "Ma_Loi": f"FROZEN_FAIL_{fail_idx:02d}",
                "Sample_ID": sid,
                "File": fname,
                "Form_GT": gt.get("type_id"),
                "Form_AI": pred_form,
                "Expected_Status": expected_status,
                "Actual_Status": actual_status,
                "Needs_HITL": needs_review,
                "Sai_Lech_Truong": "; ".join(err_fields) if err_fields else "Khác trạng thái thẩm định",
                "Rule_Alerts": rule_msgs[:300],
            })

        per_doc_rows.append({
            "STT": idx,
            "Sample_ID": sid,
            "File": fname,
            "Form_GT": gt.get("type_id"),
            "Form_AI": pred_form,
            "MSSV_GT": gt.get("student_id", ""),
            "MSSV_AI": ent.get("student_id", ""),
            "MSSV_Match": sid_ok,
            "HoTen_GT": gt.get("student_name", ""),
            "HoTen_AI": ent.get("student_name", ""),
            "HoTen_Match": name_ok,
            "SDT_GT": gt.get("phone", ""),
            "SDT_AI": ent.get("phone", ""),
            "SDT_Match": phone_ok,
            "Courses_GT": len(gt_codes),
            "Courses_Matched": code_hits,
            "Expected_Status": expected_status,
            "Actual_Status": actual_status,
            "Verdict_Safe_Match": verdict_ok,
            "Needs_HITL": needs_review,
            "Latency_s": round(elapsed_s, 2),
        })
        mark = "✅" if verdict_ok and not err_fields else "⚠️"
        print(
            f"  {mark} [{idx:02d}/{len(image_files):02d}] {sid} ({gt.get('type_id'):<16}) | "
            f"Exp={expected_status:<7} Act={actual_status:<7} | "
            f"MSSV={sid_ok} Name={name_ok} Phone={phone_ok} | {elapsed_s:.2f}s"
        )

    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    df_docs = pd.DataFrame(per_doc_rows)
    out_docs = os.path.join(ARTIFACT_DIR, f"final_blind_test_{tag_name}_per_doc.csv")
    df_docs.to_csv(out_docs, index=False, encoding="utf-8-sig")

    field_rows = []
    tot_c, tot_n = 0, 0
    for k, st in field_stats.items():
        acc = (st["correct"] / st["total"] * 100.0) if st["total"] > 0 else 0.0
        tot_c += st["correct"]
        tot_n += st["total"]
        field_rows.append({
            "Ma_Truong": k,
            "Ten_Truong": st["label"],
            "So_Dung_Tren_Tong": f"{st['correct']} / {st['total']}",
            "Exact_Match_%": round(acc, 2),
        })
    overall_acc = (tot_c / tot_n * 100.0) if tot_n > 0 else 0.0
    field_rows.append({
        "Ma_Truong": "OVERALL",
        "Ten_Truong": "Tổng hợp toàn bộ trường (Field-level)",
        "So_Dung_Tren_Tong": f"{tot_c} / {tot_n}",
        "Exact_Match_%": round(overall_acc, 2),
    })
    df_fields = pd.DataFrame(field_rows)
    out_fields = os.path.join(ARTIFACT_DIR, f"final_blind_test_{tag_name}_field_accuracy.csv")
    df_fields.to_csv(out_fields, index=False, encoding="utf-8-sig")

    df_fails = pd.DataFrame(failure_rows)
    out_fails = os.path.join(ARTIFACT_DIR, f"final_blind_test_{tag_name}_failure_cases.csv")
    df_fails.to_csv(out_fails, index=False, encoding="utf-8-sig")

    if os.path.exists(DEMO_ARTIFACT_DIR):
        for p in [out_docs, out_fields, out_fails]:
            shutil.copy2(p, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(p)))

    far = (false_accept_count / max(1, violation_total)) * 100.0
    frr = (false_reject_count / max(1, valid_total)) * 100.0
    verdict_acc = (exact_verdict_matches / max(1, len(per_doc_rows))) * 100.0

    print("\n" + "=" * 84)
    print(f"📊 TỔNG KẾT BLIND TEST ĐỘC LẬP ({tag_name.upper()} | N = {len(per_doc_rows)} ảnh)")
    print("=" * 84)
    print(f"  • Độ chính xác thẩm định trước HITL : {exact_verdict_matches}/{len(per_doc_rows)} ({verdict_acc:.2f}%)")
    print(f"  • Tỷ lệ chấp thuận sai (FAR)        : {false_accept_count}/{violation_total} ({far:.2f}%)")
    print(f"  • Tỷ lệ báo nhầm / từ chối sai (FRR): {false_reject_count}/{valid_total} ({frr:.2f}%)")
    print(f"  • Field-level Exact Match tổng hợp  : {tot_c}/{tot_n} ({overall_acc:.2f}%)")
    print(f"  • Số ca có sai lệch / cần HITL      : {len(failure_rows)}/{len(per_doc_rows)}")
    print("-" * 84)
    for r in field_rows[:-1]:
        print(f"    - {r['Ten_Truong']:<38}: {r['So_Dung_Tren_Tong']:<10} ({r['Exact_Match_%']:.2f}%)")
    print("=" * 84 + "\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Strictly Blind Hold-Out v2 (Frozen Pipeline)")
    parser.add_argument("--generate-only", action="store_true", help="Chỉ sinh 30 hồ sơ mới (clean_scans + simulated_scans)")
    parser.add_argument("--eval-only", action="store_true", help="Chỉ chạy đánh giá 1 lần trên bộ đã sinh")
    args = parser.parse_args()

    manifest_path = os.path.join(OUT_ROOT, "final_test_manifest.json")
    if not args.eval_only:
        manifest_path = generate_frozen_blind_dataset()
    if not args.generate_only:
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        engine = DocumentLayoutAndOCR(
            yolo_model_path=DEFAULT_YOLO_WEIGHTS,
            ocr_weights_path=DEFAULT_OCR_WEIGHTS,
            device=device,
            conf_threshold=0.35,
            imgsz=1280,
        )
        evaluate_once(engine, manifest_path, "clean_scans", "frozen_clean")
        evaluate_once(engine, manifest_path, "simulated_scans", "frozen_simscan")
