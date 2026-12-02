# -*- coding: utf-8 -*-
"""
Blind End-to-End Evaluator for the Independent Hold-Out Final Test Set (30 Unseen Documents).
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)

Đáp ứng trực tiếp Góp ý số 2, 3, 4 và yêu cầu tuần 7 của TS. Bùi Mạnh Quân:
- Đánh giá hoàn toàn tự động và trung thực (KHÔNG hardcode số liệu) trên tập
  final_blind_test_30 (FTEST_001 .. FTEST_030) chưa từng xuất hiện ở cả YOLO lẫn VietOCR.
- Hỗ trợ 2 chế độ:
  1. --mode clean : Đánh giá trên 30 ảnh quét sạch (final_blind_test_30/clean_scans/)
  2. --mode real  : Đánh giá trên ảnh chụp camera thực tế (final_blind_test_30/real_photos/)
     - Tự động gom nhóm theo Document ID (FTEST_xxx) nếu 1 hồ sơ có nhiều góc chụp.
- Tự động tính toán và xuất 3 bảng CSV thực chứng:
  1. final_blind_test_<mode>_per_doc.csv       (chi tiết từng hồ sơ + trạng thái dự đoán vs kỳ vọng)
  2. final_blind_test_<mode>_field_accuracy.csv (Số đúng / Tổng số tách riêng từng trường)
  3. final_blind_test_<mode>_failure_cases.csv  (bảng Failure Cases tự động trích từ lỗi thật)
"""

import os
import re
import sys
import json
import time
import glob
import argparse
import shutil
import unicodedata
import pandas as pd
import torch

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

from pipeline.core.inference_engine import (
    DocumentLayoutAndOCR,
    DEFAULT_YOLO_WEIGHTS,
    DEFAULT_OCR_WEIGHTS,
)

ARTIFACT_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
DEMO_ARTIFACT_DIR = os.path.join(
    BASE_DIR, "HCMUTE_DocAI_Demo_Package", "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2"
)


def _norm_text(val):
    if val is None:
        return ""
    s = unicodedata.normalize("NFC", str(val)).strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s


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


def _extract_sample_id_from_filename(filename):
    m = re.search(r"(FTEST_\d{3})", filename, flags=re.IGNORECASE)
    return m.group(1).upper() if m else None


def evaluate_blind_test(mode="clean", device=None, dataset_dir=None, use_scanner=False):
    dataset_dir = dataset_dir or os.path.join(BASE_DIR, "final_blind_test_30")
    manifest_path = os.path.join(dataset_dir, "final_test_manifest.json")
    if not os.path.exists(manifest_path):
        raise FileNotFoundError(
            f"Chưa tìm thấy {manifest_path}. Hãy chạy `python pipeline/data_gen/generate_final_blind_test_30.py` trước."
        )

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    samples_by_id = {s["sample_id"]: s for s in manifest["samples"]}

    if mode == "clean":
        img_dir = os.path.join(dataset_dir, "clean_scans")
    elif mode == "real":
        img_dir = os.path.join(dataset_dir, "real_photos")
    else:
        raise ValueError("mode phải là 'clean' hoặc 'real'.")

    image_files = sorted(
        glob.glob(os.path.join(img_dir, "*.png"))
        + glob.glob(os.path.join(img_dir, "*.jpg"))
        + glob.glob(os.path.join(img_dir, "*.jpeg"))
    )
    if not image_files:
        print(f"⚠️ Không tìm thấy ảnh nào trong: {img_dir}")
        if mode == "real":
            print("👉 Hãy chụp ảnh 30 hồ sơ FTEST_001..FTEST_030 và đặt vào thư mục trên với tên FTEST_xxx_cam1.jpg.")
        return None

    device = device or ("cuda:0" if torch.cuda.is_available() else "cpu")
    tag_mode = f"{mode}_scanned" if use_scanner else mode
    scanner = None
    scanned_save_dir = None
    if use_scanner:
        from PIL import Image, ImageOps
        from pipeline.core.document_scanner import default_scanner
        scanner = default_scanner
        scanned_save_dir = os.path.join(dataset_dir, f"{mode}_photos_scanned")
        os.makedirs(scanned_save_dir, exist_ok=True)

    print("=" * 84)
    print(
        f"🧪 ĐÁNH GIÁ MÙ TẬP KIỂM THỬ CUỐI ĐỘC LẬP "
        f"(mode={tag_mode.upper()} | {len(image_files)} ảnh | scanner={use_scanner} | device={device})"
    )
    print("=" * 84)

    engine = DocumentLayoutAndOCR(
        yolo_model_path=DEFAULT_YOLO_WEIGHTS,
        ocr_weights_path=DEFAULT_OCR_WEIGHTS,
        device=device,
        conf_threshold=0.35,
        imgsz=1280,
    )

    # Counters for exact per-field metrics (Số đúng / Tổng số)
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
        sid = _extract_sample_id_from_filename(fname)
        gt = samples_by_id.get(sid)
        if not gt:
            print(f"  ⚠️ Bỏ qua {fname}: không khớp mã FTEST_xxx trong manifest.")
            continue

        t0 = time.perf_counter()
        if scanner is not None:
            from PIL import Image, ImageOps
            raw_pil = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
            # Chỉ quét nắn phẳng từng trang đơn (ảnh ghép dọc nhiều trang T10 giữ nguyên chiều dài)
            if raw_pil.height < int(raw_pil.width * 2.2):
                proc_pil, scan_meta = scanner.scan(raw_pil)
            else:
                proc_pil, scan_meta = raw_pil, {"warped": False}
            if scanned_save_dir:
                proc_pil.save(os.path.join(scanned_save_dir, fname), "JPEG", quality=92)
            proc_pil.filename = fname
            res = engine.process_document(proc_pil, validate=True)
        else:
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

        # Compare individual fields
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

        # Course codes / scores / credits comparison (multiset / ordered match)
        gt_codes = [c.strip().upper() for c in gt.get("course_codes", []) if c and str(c).strip()]
        pred_codes = [str(c.get("course_code", "")).strip().upper() for c in courses_pred if c.get("course_code")]
        code_hits = 0
        if gt_codes:
            pred_pool = pred_codes.copy()
            for gc in gt_codes:
                field_stats["course_code"]["total"] += 1
                if gc in pred_pool:
                    field_stats["course_code"]["correct"] += 1
                    pred_pool.remove(gc)
                    code_hits += 1

        gt_scores = [_norm_score(s) for s in gt.get("scores", []) if _norm_score(s)]
        pred_scores = [_norm_score(c.get("score", "")) for c in courses_pred if _norm_score(c.get("score", ""))]
        score_hits = 0
        if gt_scores:
            pred_pool = pred_scores.copy()
            for gs in gt_scores:
                field_stats["score"]["total"] += 1
                if gs in pred_pool:
                    field_stats["score"]["correct"] += 1
                    pred_pool.remove(gs)
                    score_hits += 1

        gt_creds = [_norm_digits(cr) for cr in gt.get("credits", []) if _norm_digits(cr)]
        pred_creds = [_norm_digits(c.get("credits", "")) for c in courses_pred if _norm_digits(c.get("credits", ""))]
        if gt_creds:
            pred_pool = pred_creds.copy()
            for gcr in gt_creds:
                field_stats["credits"]["total"] += 1
                if gcr in pred_pool:
                    field_stats["credits"]["correct"] += 1
                    pred_pool.remove(gcr)

        # Signature & Stamp presence (chỉ tính cho đơn từ T01..T09, bỏ qua bảng điểm T10)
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

        # FAR / FRR tracking
        if expected_status == "VALID":
            valid_total += 1
            if actual_status != "VALID":
                false_reject_count += 1
        else:
            violation_total += 1
            # Hồ sơ KHÔNG ĐỦ ĐIỀU KIỆN nhưng bị kết luận ĐỦ ĐIỀU KIỆN (VALID) -> False Acceptance!
            if actual_status == "VALID":
                false_accept_count += 1

        verdict_ok = (actual_status == expected_status) or (
            expected_status in ("INVALID", "WARNING") and actual_status in ("INVALID", "WARNING")
        )
        if verdict_ok:
            exact_verdict_matches += 1

        # Collect actual failure diagnostics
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
                "Ma_Loi": f"BLIND_FAIL_{fail_idx:02d}",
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

    # Save 3 real CSV outputs
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    df_docs = pd.DataFrame(per_doc_rows)
    out_docs = os.path.join(ARTIFACT_DIR, f"final_blind_test_{tag_mode}_per_doc.csv")
    df_docs.to_csv(out_docs, index=False, encoding="utf-8-sig")

    field_rows = []
    tot_c = 0
    tot_n = 0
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
    overall_field_acc = (tot_c / tot_n * 100.0) if tot_n > 0 else 0.0
    field_rows.append({
        "Ma_Truong": "OVERALL",
        "Ten_Truong": "Tổng hợp toàn bộ trường (Field-level)",
        "So_Dung_Tren_Tong": f"{tot_c} / {tot_n}",
        "Exact_Match_%": round(overall_field_acc, 2),
    })
    df_fields = pd.DataFrame(field_rows)
    out_fields = os.path.join(ARTIFACT_DIR, f"final_blind_test_{tag_mode}_field_accuracy.csv")
    df_fields.to_csv(out_fields, index=False, encoding="utf-8-sig")

    df_fails = pd.DataFrame(failure_rows)
    out_fails = os.path.join(ARTIFACT_DIR, f"final_blind_test_{tag_mode}_failure_cases.csv")
    df_fails.to_csv(out_fails, index=False, encoding="utf-8-sig")

    if os.path.exists(DEMO_ARTIFACT_DIR):
        for p in [out_docs, out_fields, out_fails]:
            shutil.copy2(p, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(p)))

    far = (false_accept_count / max(1, violation_total)) * 100.0
    frr = (false_reject_count / max(1, valid_total)) * 100.0
    verdict_acc = (exact_verdict_matches / max(1, len(per_doc_rows))) * 100.0

    print("\n" + "=" * 84)
    print(f"📊 TỔNG KẾT ĐÁNH GIÁ MÙ ĐỘC LẬP ({mode.upper()} | N = {len(per_doc_rows)} ảnh)")
    print("=" * 84)
    print(f"  • Độ chính xác thẩm định trước HITL : {exact_verdict_matches}/{len(per_doc_rows)} ({verdict_acc:.2f}%)")
    print(f"  • Tỷ lệ chấp thuận sai (FAR)        : {false_accept_count}/{violation_total} ({far:.2f}%)")
    print(f"  • Tỷ lệ báo nhầm / từ chối sai (FRR): {false_reject_count}/{valid_total} ({frr:.2f}%)")
    print(f"  • Field-level Exact Match tổng hợp  : {tot_c}/{tot_n} ({overall_field_acc:.2f}%)")
    print(f"  • Số ca có sai lệch / cần HITL      : {len(failure_rows)}/{len(per_doc_rows)}")
    print("-" * 84)
    for r in field_rows[:-1]:
        print(f"    - {r['Ten_Truong']:<38}: {r['So_Dung_Tren_Tong']:<10} ({r['Exact_Match_%']:.2f}%)")
    print("=" * 84)
    print(f"💾 Đã xuất kết quả tại:\n  - {out_docs}\n  - {out_fields}\n  - {out_fails}")
    return df_docs, df_fields, df_fails


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Blind End-to-End Evaluation on 30 Unseen Documents")
    parser.add_argument("--mode", choices=["clean", "real"], default="clean", help="clean (clean_scans) hoặc real (real_photos)")
    parser.add_argument("--device", default=None, help="cpu hoặc cuda:0")
    parser.add_argument("--use-scanner", action="store_true", help="Bật tiền xử lý cắt khung giấy & nắn phẳng (Auto Doc Scanner)")
    args = parser.parse_args()
    evaluate_blind_test(mode=args.mode, device=args.device, use_scanner=args.use_scanner)
