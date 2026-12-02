# -*- coding: utf-8 -*-
"""
Script tái lập kiểm chứng Positive + Negative ĐỘC LẬP cho Chữ ký & Mộc đỏ (v2.7 — Non-Circular).

Điểm nâng cấp phương pháp luận so với bản v2.6:
  1. KHÔNG xóa bằng hộp dự đoán của chính detector đang chấm (tránh lỗi circular erasure).
     Thay vào đó, đọc tọa độ cố định đã kiểm duyệt từ `sig_stamp_ground_truth_boxes.json`
     (diện tích xóa trung bình < 2% trang giấy, giữ nguyên 100% văn bản in, bảng và footer ISO).
  2. Chạy đối chứng (Sanity Check) giữa bộ phát hiện CŨ (pre-v2.4: dilate(14,7) + HoughCircles)
     và bản HIỆN TẠI (v2.7: YOLOv11n + Raw Cursive CC + Circular Ring) trên CÙNG tập ảnh
     Negative độc lập đó — chứng minh tập Negative thực sự bóc trần được lỗi dương tính giả.
  3. Gọi đúng hàm `default_scanner.scan(raw_pil)` cho ảnh chụp thật `demo_samples/FTEST_021_IMG_3008.jpg`.

Lưu ý minh bạch học thuật:
  Đây là kiểm chứng hậu kiểm nội miền (in-domain post-audit verification) trên các tập dữ liệu
  sẵn có (không thay thế kết quả kiểm thử mù đóng băng 1 lần chạy ban đầu `20/30, 75.14%`).

Cách chạy từ thư mục gốc dự án hoặc HCMUTE_DocAI_Demo_Package:
  python pipeline/evaluation/verify_sig_stamp_pos_neg.py
"""
import os
import sys
import csv
import json
import glob
import time
import cv2
import numpy as np
from PIL import Image, ImageOps

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("YOLO_CONFIG_DIR", os.path.join(BASE_DIR, ".temp", "ultralytics"))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass

import torch
from pipeline.core.inference_engine import DocumentLayoutAndOCR, CLASS_NAMES
from pipeline.core.document_scanner import default_scanner


def erase_boxes_with_bg(img_pil, boxes, pad=18):
    """Xóa sạch các vùng hộp từ tọa độ Ground-Truth cố định bằng màu nền giấy cục bộ."""
    arr = np.array(img_pil.convert("RGB")).copy()
    h, w = arr.shape[:2]
    for b in boxes:
        x0, y0, x1, y1 = int(b[0]), int(b[1]), int(b[2]), int(b[3])
        ex0, ey0 = max(0, x0 - pad), max(0, y0 - pad)
        ex1, ey1 = min(w, x1 + pad), min(h, y1 + pad)
        ring_px = []
        if ey0 > 4:
            ring_px.append(arr[max(0, ey0 - 6):ey0, ex0:ex1].reshape(-1, 3))
        if ey1 < h - 4:
            ring_px.append(arr[ey1:min(h, ey1 + 6), ex0:ex1].reshape(-1, 3))
        if ex0 > 4:
            ring_px.append(arr[ey0:ey1, max(0, ex0 - 6):ex0].reshape(-1, 3))
        if ex1 < w - 4:
            ring_px.append(arr[ey0:ey1, ex1:min(w, ex1 + 6)].reshape(-1, 3))
        if ring_px:
            bg = np.percentile(np.vstack(ring_px), 85, axis=0).astype(np.uint8)
        else:
            bg = np.array([250, 250, 250], dtype=np.uint8)
        arr[ey0:ey1, ex0:ex1] = bg
    return Image.fromarray(arr)


def run_legacy_pre_v24_detector(img_pil, form_type):
    """
    Tái hiện đúng logic CŨ (trước bản vá v2.4) để chạy đối chứng (Sanity Check) trên
    CÙNG ảnh Negative độc lập:
      - Chữ ký cũ: dilate(14, 7) + chấp nhận mọi cụm 0.06 <= ink_ratio <= 0.45, bh >= 18
      - Mộc cũ: HoughCircles(param2=42) + ring_ink >= 0.06 khi không thấy mộc đỏ
    """
    if form_type == "T10_BANG_DIEM":
        return 0, 0
    arr = np.array(img_pil.convert("RGB"))
    h, w = arr.shape[:2]

    # 1. Legacy signature fallback (dilate 14x7 -> merges printed text into ~15-20 blobs)
    high_sig = {"T02_HOC_2CTDT", "T03_CHUYEN_HE", "T06_BAN_SAO_SO_GOC", "T07_CHUYEN_DIEM_NN", "T08_THAY_THE_MON", "T09_MIEN_THI"}
    sy = int(h * 0.33) if form_type in high_sig else int(h * 0.66)
    ey = int(h * 0.94)
    roi = arr[sy:ey, :]
    gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
    bw = cv2.adaptiveThreshold(~gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 25, -14)
    r, g, b = roi[:, :, 0].astype(np.int16), roi[:, :, 1].astype(np.int16), roi[:, :, 2].astype(np.int16)
    blue = ((b - r >= 16) & (b - g >= 6) & (b >= 55)).astype(np.uint8) * 255
    dil = cv2.dilate(bw | blue, cv2.getStructuringElement(cv2.MORPH_RECT, (14, 7)))
    cnts, _ = cv2.findContours(dil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sig_cnt = 0
    for c in cnts:
        x, y, bw_c, bh_c = cv2.boundingRect(c)
        if bh_c >= 18 and bw_c >= 30 and 0.6 <= (bw_c / float(bh_c)) <= 6.0:
            ratio = float(np.mean(bw[y:y + bh_c, x:x + bw_c] > 0))
            if 0.06 <= ratio <= 0.45:
                sig_cnt += 1

    # 2. Legacy stamp fallback (HoughCircles param2=42, ring_ink >= 0.06)
    st_cnt = 0
    if form_type != "T01_DIEM_I":
        roi_s = arr[int(h * 0.30):int(h * 0.92), :]
        gs = cv2.cvtColor(roi_s, cv2.COLOR_RGB2GRAY)
        blur = cv2.GaussianBlur(gs, (5, 5), 1.2)
        min_r = max(28, int(w * 0.025))
        max_r = max(85, int(w * 0.075))
        circles = cv2.HoughCircles(blur, cv2.HOUGH_GRADIENT, dp=1.2, minDist=max(80, min_r * 2),
                                   param1=120, param2=42, minRadius=min_r, maxRadius=max_r)
        if circles is not None:
            for cx, cy, cr in np.round(circles[0, :]).astype(int)[:2]:
                y0, y1 = max(0, cy - cr), min(gs.shape[0], cy + cr)
                x0, x1 = max(0, cx - cr), min(gs.shape[1], cx + cr)
                patch = gs[y0:y1, x0:x1]
                if patch.size > 0 and float(np.mean(patch < 195)) >= 0.06:
                    st_cnt += 1
    return sig_cnt, st_cnt


def get_rule_codes(res):
    val = res.get("validation") or {}
    reasons = val.get("manual_review_reasons") or []
    codes = [m[1:m.index("]")] if (m.startswith("[") and "]" in m) else str(m)[:32] for m in reasons]
    return val.get("status", "UNKNOWN"), codes, val.get("form_type", "UNKNOWN")


def run_yolo_cv_rule(engine, img_pil, form_type):
    """Chạy đúng YOLOv11n + _is_valid_stamp/_is_valid_signature + fallback mộc/chữ ký v2.7 + Rule Engine."""
    w_img, h_img = img_pil.size
    res = {
        "document_file": "eval.png",
        "image_size": {"width": w_img, "height": h_img},
        "entities": {},
        "courses_table": [],
        "verification": {"has_signature": False, "signature_count": 0, "has_stamp": False, "stamp_count": 0},
        "raw_detections": [],
    }
    scan_conf = min(0.20, engine.conf_threshold)
    yolo_results = engine.yolo_model(img_pil, conf=scan_conf, imgsz=engine.imgsz, verbose=False)[0]
    boxes = yolo_results.boxes.xyxy.cpu().numpy()
    classes = yolo_results.boxes.cls.cpu().numpy().astype(int)
    confidences = yolo_results.boxes.conf.cpu().numpy()
    ver = res["verification"]
    for box, cls_idx, score in zip(boxes, classes, confidences):
        cls_name = CLASS_NAMES[cls_idx] if cls_idx < len(CLASS_NAMES) else f"class_{cls_idx}"
        score = float(score)
        x0, y0, x1, y1 = map(int, box)
        if cls_name != "signature" and score < engine.conf_threshold:
            continue
        if cls_name == "stamp":
            if score < 0.30 or not engine._is_valid_stamp(img_pil, (x0, y0, x1, y1)):
                continue
            ver["has_stamp"] = True
            ver["stamp_count"] += 1
            res["raw_detections"].append({"class_name": "stamp", "confidence": round(score, 3), "box": [x0, y0, x1, y1], "text": "[MỘC DẤU ĐỎ]"})
        elif cls_name == "signature":
            if not engine._is_valid_signature((x0, y0, x1, y1), score, h_img=h_img, img_pil=img_pil):
                continue
            ver["has_signature"] = True
            ver["signature_count"] += 1
            res["raw_detections"].append({"class_name": "signature", "confidence": round(score, 3), "box": [x0, y0, x1, y1], "text": "[CHỮ KÝ]"})
        else:
            res["raw_detections"].append({"class_name": cls_name, "confidence": round(score, 3), "box": [x0, y0, x1, y1], "text": ""})

    table_bottom_y = None
    if form_type not in ("T02_HOC_2CTDT", "T03_CHUYEN_HE", "T06_BAN_SAO_SO_GOC", "T10_BANG_DIEM"):
        table_bottom_y = engine._extract_table_grid_fallback(img_pil, res, form_type=form_type, detect_rows=False)

    engine._detect_circular_stamps_fallback(img_pil, res, form_type=form_type)
    engine._extract_signatures_footer(img_pil, res, table_bottom_y=table_bottom_y, form_type=form_type)
    res["validation"] = engine.rule_engine.validate(res, form_type=form_type)
    return res


def main():
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    art_dir = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
    yolo_w = os.path.join(art_dir, "yolo11_domain_adapted_best.pt")
    ocr_w = os.path.join(BASE_DIR, "HCMUTE_VietOCR_Finetuned_Artifacts", "vietocr_hcmute_finetuned.pth")
    gt_json_path = os.path.join(art_dir, "sig_stamp_ground_truth_boxes.json")
    csv_out = os.path.join(art_dir, "signature_stamp_pos_neg_verification.csv")

    if not os.path.exists(gt_json_path):
        raise FileNotFoundError(f"Thiếu file tọa độ cố định độc lập: {gt_json_path}")
    gt_db = json.load(open(gt_json_path, encoding="utf-8"))
    gt_samples = gt_db["samples"]
    pad_px = int(gt_db.get("_meta", {}).get("pad_px", 18))

    print(f"[INIT] Loading DocumentLayoutAndOCR on {device}...", flush=True)
    print(f"[INIT] Loaded {len(gt_samples)} STATIC non-circular GT erasure box records from {os.path.basename(gt_json_path)}.", flush=True)
    engine = DocumentLayoutAndOCR(
        yolo_model_path=yolo_w,
        ocr_model_name="vgg_transformer",
        ocr_weights_path=ocr_w,
        device=device,
        conf_threshold=0.25,
        imgsz=1280,
    )

    # 1. Real demo photo check: demo_samples/FTEST_021_IMG_3008.jpg (RAW + real default_scanner.scan())
    demo_real = os.path.join(BASE_DIR, "demo_samples", "FTEST_021_IMG_3008.jpg")
    if os.path.exists(demo_real):
        print("\n" + "=" * 96)
        print("1. REAL DEMO PHOTO CHECK: demo_samples/FTEST_021_IMG_3008.jpg (T07 — RAW vs default_scanner.scan())")
        print("=" * 96)
        raw_pil = ImageOps.exif_transpose(Image.open(demo_real)).convert("RGB")
        scanned_pil, scan_meta = default_scanner.scan(raw_pil)
        print(f"  [Scanner] RAW size={raw_pil.size} -> default_scanner.scan() size={scanned_pil.size} (warped={scan_meta.get('warped', True) if isinstance(scan_meta, dict) else scan_meta})")

        # Full E2E OCR check on scanned_pil to prove MSSV 2211590 is extracted when Auto-Scanner is ON
        e2e_scan = engine.process_document(scanned_pil, validate=True)
        print(f"  [E2E Scanned OCR] MSSV={e2e_scan['entities'].get('student_id')!r} | Name={e2e_scan['entities'].get('student_name')!r} | "
              f"Sig={e2e_scan['verification']['signature_count']} | Stamp={e2e_scan['verification']['stamp_count']} | Status={e2e_scan['validation']['status']}")

        for key_tag, label, pil in [
            ("DEMO_RAW::FTEST_021_IMG_3008.jpg", "RAW PHOTO", raw_pil),
            ("DEMO_SCANNED::FTEST_021_IMG_3008.jpg", "SCANNED (scan())", scanned_pil),
        ]:
            gt_rec = gt_samples[key_tag]
            rp = run_yolo_cv_rule(engine, pil, "T07_CHUYEN_DIEM_NN")
            vp = rp["verification"]
            neg_pil = erase_boxes_with_bg(pil, gt_rec["sig_boxes"] + gt_rec["stamp_boxes"], pad=pad_px)
            leg_sig, leg_st = run_legacy_pre_v24_detector(neg_pil, "T07_CHUYEN_DIEM_NN")
            rn = run_yolo_cv_rule(engine, neg_pil, "T07_CHUYEN_DIEM_NN")
            vn = rn["verification"]
            _, n_codes, _ = get_rule_codes(rn)
            print(f"  [{label:<17}] erased={gt_rec['erased_area_pct']:.2f}% | POS v2.7: sig={vp['signature_count']}/1 st={vp['stamp_count']}/1 | "
                  f"NEG(GT) LEGACY: sig={leg_sig} st={leg_st} vs v2.7: sig={vn['signature_count']} st={vn['stamp_count']} "
                  f"(R32={any('R32' in c for c in n_codes)}, R33={any('R33' in c for c in n_codes)})")

    # 2. Full Non-Circular Pos+Neg Benchmark (LEGACY vs v2.7) across all 3 tiers
    rows = []

    def eval_dataset(dataset_name, items):
        if not items:
            return
        print("\n" + "=" * 96)
        print(f"BENCHMARK (NON-CIRCULAR GT ERASURE): {dataset_name} ({len(items)} Pos + {len(items)} Independent Neg)")
        print("=" * 96)
        p_sig = p_st = p_st_tot = n_sig = n_st = exact_cnt = exact_sig = r32_hit = r33_hit = 0
        leg_n_sig_ok = leg_n_st_ok = 0
        t_s = time.time()
        for sid, ft, img_path in items:
            gt_key = f"{dataset_name}::{sid}"
            if gt_key not in gt_samples:
                raise KeyError(f"Thiếu tọa độ GT cố định cho {gt_key}")
            gt_rec = gt_samples[gt_key]
            assert gt_rec["erased_area_pct"] < 4.5, f"Erased area too large on {gt_key}"

            exp_st = 0 if ft == "T01_DIEM_I" else (2 if ft in ("T03_CHUYEN_HE", "T08_THAY_THE_MON") else 1)
            exp_sig = 5 if ft == "T01_DIEM_I" else (3 if ft == "T08_THAY_THE_MON" else 1)
            im_orig = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")

            # POSITIVE RUN (v2.7)
            res_p = run_yolo_cv_rule(engine, im_orig, ft)
            vp = res_p["verification"]
            p_sig_cnt, p_st_cnt = vp["signature_count"], vp["stamp_count"]

            if p_sig_cnt >= 1:
                p_sig += 1
            if p_sig_cnt == exp_sig:
                exact_sig += 1
            if exp_st > 0:
                p_st_tot += 1
                if p_st_cnt >= 1:
                    p_st += 1
            if p_sig_cnt == exp_sig and p_st_cnt == exp_st:
                exact_cnt += 1

            # INDEPENDENT NEGATIVE IMAGE (using ONLY frozen GT boxes — NEVER detector output!)
            im_neg = erase_boxes_with_bg(im_orig, gt_rec["sig_boxes"] + gt_rec["stamp_boxes"], pad=pad_px)

            # SANITY CHECK: LEGACY PRE-v2.4 on exact same independent Negative image
            leg_sig_cnt, leg_st_cnt = run_legacy_pre_v24_detector(im_neg, ft)
            if leg_sig_cnt == 0:
                leg_n_sig_ok += 1
            if leg_st_cnt == 0:
                leg_n_st_ok += 1

            # CURRENT v2.7 on exact same independent Negative image
            res_n = run_yolo_cv_rule(engine, im_neg, ft)
            vn = res_n["verification"]
            n_sig_cnt, n_st_cnt = vn["signature_count"], vn["stamp_count"]
            n_status, n_codes, _ = get_rule_codes(res_n)
            has_r32 = any("R32" in c for c in n_codes)
            has_r33 = any("R33" in c for c in n_codes)

            if n_sig_cnt == 0:
                n_sig += 1
            if n_st_cnt == 0:
                n_st += 1
            if has_r32:
                r32_hit += 1
            if exp_st > 0 and has_r33:
                r33_hit += 1

            if p_sig_cnt != exp_sig or p_st_cnt != exp_st or n_sig_cnt > 0 or n_st_cnt > 0 or sid in ("BTEST_020",):
                print(f"  {sid} ({ft:<18}, erased={gt_rec['erased_area_pct']:.2f}%): POS v2.7 sig={p_sig_cnt}/{exp_sig} st={p_st_cnt}/{exp_st} | "
                      f"NEG(GT) LEGACY sig={leg_sig_cnt} st={leg_st_cnt} vs v2.7 sig={n_sig_cnt} st={n_st_cnt} (R32={has_r32}, R33={has_r33})")

            rows.append({
                "dataset": dataset_name,
                "sample_id": sid,
                "form_type": ft,
                "erased_area_pct": gt_rec["erased_area_pct"],
                "exp_sig_count": exp_sig,
                "exp_stamp_count": exp_st,
                "pos_sig_count": p_sig_cnt,
                "pos_stamp_count": p_st_cnt,
                "legacy_neg_sig_count": leg_sig_cnt,
                "legacy_neg_stamp_count": leg_st_cnt,
                "v27_neg_sig_count": n_sig_cnt,
                "v27_neg_stamp_count": n_st_cnt,
                "neg_status": n_status,
                "neg_triggers_R32": has_r32,
                "neg_triggers_R33": has_r33,
                "neg_failed_rules": "; ".join(n_codes),
            })

        n_tot = len(items)
        print(f"  === {dataset_name} ({time.time() - t_s:.1f}s) ===")
        print(f"    POS Presence Recall   -> Sig: {p_sig}/{n_tot} ({p_sig/n_tot*100:.1f}%) | Stamp: {p_st}/{p_st_tot} ({p_st/p_st_tot*100:.1f}%)")
        print(f"    POS Exact-Count       -> Sig Exact: {exact_sig}/{n_tot} ({exact_sig/n_tot*100:.1f}%) | Both Exact: {exact_cnt}/{n_tot} ({exact_cnt/n_tot*100:.1f}%)")
        print(f"    NEG(GT) LEGACY (Old)  -> Sig TNR: {leg_n_sig_ok}/{n_tot} ({leg_n_sig_ok/n_tot*100:.1f}%) | Stamp TNR: {leg_n_st_ok}/{n_tot} ({leg_n_st_ok/n_tot*100:.1f}%)  [Proves Non-Circular!]")
        print(f"    NEG(GT) CURRENT v2.7  -> Sig TNR: {n_sig}/{n_tot} ({n_sig/n_tot*100:.1f}%) | Stamp TNR: {n_st}/{n_tot} ({n_st/n_tot*100:.1f}%)")
        print(f"    Rule Engine Gate v2.7 -> R32: {r32_hit}/{n_tot} ({r32_hit/n_tot*100:.1f}%) | R33: {r33_hit}/{p_st_tot} ({r33_hit/p_st_tot*100:.1f}%)")

    bman_path = os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2", "final_test_manifest.json")
    if os.path.exists(bman_path):
        bman = json.load(open(bman_path, encoding="utf-8"))
        btype = {s["sample_id"]: s["type_id"] for s in bman["samples"]}
        clean_dir = os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2", "clean_scans")
        if os.path.isdir(clean_dir):
            eval_dataset("BTEST_CLEAN", [
                (f"BTEST_{i:03d}", btype[f"BTEST_{i:03d}"], os.path.join(clean_dir, f"BTEST_{i:03d}.png"))
                for i in range(1, 28) if os.path.exists(os.path.join(clean_dir, f"BTEST_{i:03d}.png"))
            ])
        sim_dir = os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2", "simulated_scans")
        if os.path.isdir(sim_dir):
            eval_dataset("BTEST_SIMSCAN", [
                (f"BTEST_{i:03d}", btype[f"BTEST_{i:03d}"], os.path.join(sim_dir, f"BTEST_{i:03d}.jpg"))
                for i in range(1, 28) if os.path.exists(os.path.join(sim_dir, f"BTEST_{i:03d}.jpg"))
            ])

    fman_path = os.path.join(BASE_DIR, "final_blind_test_30", "final_test_manifest.json")
    real_dir = os.path.join(BASE_DIR, "final_blind_test_30", "real_photos_scanned")
    if os.path.exists(fman_path) and os.path.isdir(real_dir):
        fman = json.load(open(fman_path, encoding="utf-8"))
        ftype = {s["sample_id"]: s["type_id"] for s in fman["samples"]}
        ftest_real = []
        for p in sorted(glob.glob(os.path.join(real_dir, "FTEST_*.jpg"))):
            sid = os.path.basename(p)[:9]
            if sid in ftype and ftype[sid] != "T10_BANG_DIEM":
                ftest_real.append((sid, ftype[sid], p))
        eval_dataset("FTEST_REAL_SCANNED", ftest_real)

    if rows:
        with open(csv_out, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\n[DONE] Saved non-circular LEGACY-vs-v2.7 ({len(rows)*2} runs) CSV report to: {csv_out}")


if __name__ == "__main__":
    main()
