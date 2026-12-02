# -*- coding: utf-8 -*-
"""
Fair HITL Counterbalanced Evaluation Protocol & Raw Timing Log Analyzer (Week 7-8).
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)

Đáp ứng trực tiếp Góp ý số 5 của TS. Bùi Mạnh Quân:
1. Thiết kế phân công đối chứng chéo (Counterbalanced Cross-over Design) cho N >= 3 người tham gia:
   - Chia 30 hồ sơ độc lập (FTEST_001..FTEST_030 hoặc BTEST_001..BTEST_030) thành Tập A (15 hồ sơ)
     và Tập B (15 hồ sơ) cân bằng theo loại biểu mẫu.
   - Đảm bảo KHÔNG AI làm thủ công rồi làm lại HITL trên cùng một hồ sơ (0% Memory Bias).
   - Đảo thứ tự phiên làm việc (MANUAL trước vs AI_HITL trước) chống hiệu ứng học thuộc / mệt mỏi.
2. Chuẩn hóa file log thô (hitl_raw_timing_logs.csv) ghi đủ 5 công đoạn thời gian:
   - t_upload_s (tải ảnh), t_ai_infer_s (chờ AI), t_review_s (rà soát mắt),
     t_edit_s (sửa ô / nhập liệu), t_confirm_s (xác nhận lưu) -> total_time_s.
3. Chấm điểm tự động ĐỘC LẬP cả kết quả MANUAL lẫn AI_HITL với Đáp án chuẩn (final_test_manifest.json),
   tính Median, Mean +/- SD, % Tiết kiệm thời gian, Field-level Automation, Document Zero-edit,
   Verification Cost và bảng chi tiết theo từng người tham gia.
"""

import os
import re
import sys
import json
import argparse
import shutil
import unicodedata
from collections import defaultdict
import numpy as np
import pandas as pd

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARTIFACT_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
DEMO_ARTIFACT_DIR = os.path.join(
    BASE_DIR, "HCMUTE_DocAI_Demo_Package", "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2"
)
FINAL_TEST_DIR = os.path.join(BASE_DIR, "final_blind_test_30")
FROZEN_TEST_DIR = os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2")
RAW_LOG_CSV = os.path.join(ARTIFACT_DIR, "hitl_raw_timing_logs.csv")
SCHEDULE_CSV = os.path.join(ARTIFACT_DIR, "hitl_trial_schedule.csv")
SUMMARY_CSV = os.path.join(ARTIFACT_DIR, "hitl_fair_trial_summary.csv")
PER_PARTICIPANT_CSV = os.path.join(ARTIFACT_DIR, "hitl_fair_trial_per_participant.csv")
GUIDE_MD = os.path.join(ARTIFACT_DIR, "HUONG_DAN_DO_KIEM_HITL_CONG_BANG.md")

RAW_LOG_COLUMNS = [
    "trial_id",
    "participant_id",
    "session_order",
    "doc_id",
    "form_type",
    "mode",
    "t_upload_s",
    "t_ai_infer_s",
    "t_review_s",
    "t_edit_s",
    "t_confirm_s",
    "total_time_s",
    "fields_total",
    "fields_edited",
    "zero_edit_doc",
    "confirmed_status",
    "confirmed_json_path",
    "timestamp",
]


def _norm_text(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s or "")).strip().lower())


def _norm_digits(s):
    return re.sub(r"\D+", "", str(s or ""))


def load_all_gt_manifests():
    """Nạp đồng thời đáp án chuẩn của cả FTEST (final_blind_test_30) và BTEST (final_blind_test_30_frozen_v2)."""
    gt_map = {}
    for d in [FINAL_TEST_DIR, FROZEN_TEST_DIR]:
        mp = os.path.join(d, "final_test_manifest.json")
        if os.path.exists(mp):
            with open(mp, "r", encoding="utf-8") as f:
                for s in json.load(f).get("samples", []):
                    gt_map[str(s["sample_id"]).strip().upper()] = s
    return gt_map


def init_protocol(participants=None, dataset="ftest"):
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    participants = participants or ["P01_Tester1", "P02_Tester2", "P03_Tester3"]

    target_dir = FROZEN_TEST_DIR if str(dataset).lower() == "btest" else FINAL_TEST_DIR
    prefix = "BTEST" if str(dataset).lower() == "btest" else "FTEST"
    manifest_path = os.path.join(target_dir, "final_test_manifest.json")
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            samples = json.load(f).get("samples", [])
    else:
        types_10 = [
            "T01_DIEM_I", "T02_HOC_2CTDT", "T03_CHUYEN_HE", "T04_CHUYEN_DIEM", "T05_BAO_LUU",
            "T06_BAN_SAO_SO_GOC", "T07_CHUYEN_DIEM_NN", "T08_THAY_THE_MON", "T09_MIEN_THI", "T10_BANG_DIEM"
        ]
        samples = []
        idx = 1
        for tid in types_10:
            for _ in range(3):
                samples.append({"sample_id": f"{prefix}_{idx:03d}", "type_id": tid})
                idx += 1

    by_type = defaultdict(list)
    for s in samples:
        by_type[s.get("type_id", "UNKNOWN")].append(s)

    set_a, set_b = [], []
    toggle = 0
    for tid in sorted(by_type.keys()):
        for item in by_type[tid]:
            if toggle % 2 == 0:
                set_a.append(item)
            else:
                set_b.append(item)
            toggle += 1

    schedule_rows = []
    for p_idx, pid in enumerate(participants):
        if p_idx % 2 == 0:
            plan = [("Session_1", "MANUAL", set_a), ("Session_2", "AI_HITL", set_b)]
        else:
            plan = [("Session_1", "AI_HITL", set_a), ("Session_2", "MANUAL", set_b)]

        for sess, mode, doc_list in plan:
            for item in doc_list:
                schedule_rows.append({
                    "participant_id": pid,
                    "session_order": sess,
                    "mode": mode,
                    "doc_set": "SET_A" if doc_list is set_a else "SET_B",
                    "doc_id": item["sample_id"],
                    "form_type": item.get("type_id", "UNKNOWN"),
                })

    df_sched = pd.DataFrame(schedule_rows)
    df_sched.to_csv(SCHEDULE_CSV, index=False, encoding="utf-8-sig")

    if not os.path.exists(RAW_LOG_CSV):
        pd.DataFrame(columns=RAW_LOG_COLUMNS).to_csv(RAW_LOG_CSV, index=False, encoding="utf-8-sig")

    guide_content = f"""# Quy trình Đo kiểm Hiệu quả HITL Công bằng (Counterbalanced Cross-over Protocol)

## 1. Khởi chạy công cụ bấm giờ & ghi log chuyên dụng
Chạy bằng 1-click `run_hitl_timer.bat` (hoặc `streamlit run hitl_timer_app.py --server.port=8502`).

## 2. Đối tượng & Hướng dẫn trước khi đo (5 phút)
- **Số người tham gia:** N = {len(participants)} người ({', '.join(participants)}), không thuộc nhóm phát triển mô hình.
- **2 chế độ đo tự động theo đúng lịch `hitl_trial_schedule.csv`:**
  1. **Chế độ Thủ công (`MANUAL`)**: Nhấn `Bắt đầu lượt đo` → xem ảnh hồ sơ → nhập thông tin vào phiếu trống và tự dò quy chế → chọn phán quyết (`VALID / WARNING / INVALID`) → nhấn `Xác nhận & Lưu Log`.
  2. **Chế độ Hệ thống hỗ trợ (`AI_HITL`)**: Nhấn `Bắt đầu lượt đo & Chạy AI` → chờ AI trích xuất & thẩm định → rà soát bằng mắt → sửa ô sai (nếu có) và tái thẩm định → nhấn `Xác nhận & Lưu Log`.

## 3. Phân công đối chứng chéo (0% Memory Bias)
- Toàn bộ {len(samples)} hồ sơ (`{prefix}_001..{prefix}_{len(samples):03d}`) được chia cân bằng thành **Tập A ({len(set_a)} hồ sơ)** và **Tập B ({len(set_b)} hồ sơ)**.
- Công cụ tự động khóa chống trùng hồ sơ: mỗi người chỉ làm `MANUAL` trên 1 tập và `AI_HITL` trên tập còn lại.

## 4. Ghi nhận đủ 5 thành phần thời gian (`hitl_raw_timing_logs.csv`)
1. `t_upload_s`: Thời gian mở / nạp ảnh hồ sơ.
2. `t_ai_infer_s`: Thời gian AI suy luận (bằng `0` ở chế độ `MANUAL`).
3. `t_review_s`: Thời gian đọc rà soát bằng mắt (tính cả hồ sơ Zero-edit).
4. `t_edit_s`: Thời gian nhập liệu (`MANUAL`) hoặc sửa ô sai (`AI_HITL`, bằng `0` nếu Zero-edit).
5. `t_confirm_s`: Thời gian bấm xác nhận lưu kết quả.

## 5. Chấm điểm độc lập & tổng hợp báo cáo
Nhấn nút **Chạy phân tích & Chấm điểm độc lập** ngay trên Tab 3 của `hitl_timer_app.py` hoặc chạy lệnh:
```bash
python pipeline/core/hitl_fair_protocol.py --analyze
```
"""
    with open(GUIDE_MD, "w", encoding="utf-8") as f:
        f.write(guide_content)

    if os.path.exists(DEMO_ARTIFACT_DIR):
        for p in [SCHEDULE_CSV, RAW_LOG_CSV, GUIDE_MD]:
            if os.path.exists(p):
                shutil.copy2(p, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(p)))

    print("=" * 80)
    print("✅ ĐÃ KHỞI TẠO QUY TRÌNH ĐO KIỂM HITL CÔNG BẰNG (COUNTERBALANCED PROTOCOL)")
    print(f"  • Lịch phân công chéo : {SCHEDULE_CSV} ({len(schedule_rows)} lượt đo)")
    print(f"  • File log thô chuẩn  : {RAW_LOG_CSV}")
    print(f"  • Tài liệu hướng dẫn  : {GUIDE_MD}")
    print("=" * 80)


def _grade_confirmed_subset(sub_df, gt_map):
    graded_ok = 0
    graded_total = 0
    verdict_ok_cnt = 0
    for _, row in sub_df.iterrows():
        did = str(row.get("doc_id", "")).strip().upper()
        gt = gt_map.get(did)
        jpath = str(row.get("confirmed_json_path", "")).strip()
        if not gt:
            continue
        exp_v = str(gt.get("expected_status", "VALID")).strip().upper()
        if jpath and os.path.exists(jpath):
            with open(jpath, "r", encoding="utf-8") as fj:
                saved = json.load(fj)
            ent = saved.get("entities", {}) or {}
            st_ok = (_norm_digits(ent.get("student_id")) == _norm_digits(gt.get("student_id"))) if _norm_digits(gt.get("student_id")) else True
            nm_ok = (_norm_text(ent.get("student_name")) == _norm_text(gt.get("student_name"))) if _norm_text(gt.get("student_name")) else True
            verdict = str(saved.get("validation", {}).get("status") or row.get("confirmed_status", "")).strip().upper()
            v_ok = (verdict == exp_v) or (exp_v != "VALID" and verdict != "VALID")
            graded_total += 1
            if v_ok:
                verdict_ok_cnt += 1
            if st_ok and nm_ok and v_ok:
                graded_ok += 1
        else:
            verdict = str(row.get("confirmed_status", "")).strip().upper()
            if verdict:
                v_ok = (verdict == exp_v) or (exp_v != "VALID" and verdict != "VALID")
                graded_total += 1
                if v_ok:
                    verdict_ok_cnt += 1
                    graded_ok += 1
    return graded_ok, verdict_ok_cnt, graded_total


def analyze_logs(log_csv=RAW_LOG_CSV, save_outputs=True):
    if not os.path.exists(log_csv):
        raise FileNotFoundError(f"Chưa tìm thấy file log: {log_csv}")

    df = pd.read_csv(log_csv)
    if df.empty:
        print("⚠️ File hitl_raw_timing_logs.csv hiện chưa có lượt đo thực tế nào.")
        print("👉 Hãy chạy `run_hitl_timer.bat` (hoặc `streamlit run hitl_timer_app.py`) để ghi nhận lượt đo thật.")
        return None

    # 1. Kiểm tra Zero Memory Overlap (không ai làm cả MANUAL và AI_HITL trên cùng doc_id)
    overlap_pairs = []
    for (pid, did), grp in df.groupby(["participant_id", "doc_id"]):
        modes = set(grp["mode"].astype(str).str.upper())
        if "MANUAL" in modes and "AI_HITL" in modes:
            overlap_pairs.append((pid, did))

    gt_map = load_all_gt_manifests()
    manual_df = df[df["mode"].astype(str).str.upper() == "MANUAL"]
    hitl_df = df[df["mode"].astype(str).str.upper() == "AI_HITL"]

    m_ok, m_vok, m_tot = _grade_confirmed_subset(manual_df, gt_map)
    h_ok, h_vok, h_tot = _grade_confirmed_subset(hitl_df, gt_map)

    def _stats(sub, col="total_time_s"):
        if sub.empty:
            return 0.0, 0.0, 0.0
        vals = pd.to_numeric(sub[col], errors="coerce").dropna()
        if vals.empty:
            return 0.0, 0.0, 0.0
        return float(vals.median()), float(vals.mean()), float(vals.std(ddof=1)) if len(vals) > 1 else 0.0

    m_med, m_mean, m_sd = _stats(manual_df)
    h_med, h_mean, h_sd = _stats(hitl_df)

    save_med = ((m_med - h_med) / m_med * 100.0) if m_med > 0 and h_med > 0 else 0.0
    save_mean = ((m_mean - h_mean) / m_mean * 100.0) if m_mean > 0 and h_mean > 0 else 0.0

    f_tot = int(pd.to_numeric(hitl_df["fields_total"], errors="coerce").fillna(0).sum())
    f_ed = int(pd.to_numeric(hitl_df["fields_edited"], errors="coerce").fillna(0).sum())
    field_auto = ((f_tot - f_ed) / f_tot * 100.0) if f_tot > 0 else 0.0
    avg_edits = (f_ed / len(hitl_df)) if len(hitl_df) > 0 else 0.0
    zero_edit_docs = int(hitl_df["zero_edit_doc"].astype(str).str.lower().isin(["true", "1", "yes"]).sum())
    doc_auto = (zero_edit_docs / len(hitl_df) * 100.0) if len(hitl_df) > 0 else 0.0

    zero_df = hitl_df[hitl_df["zero_edit_doc"].astype(str).str.lower().isin(["true", "1", "yes"])]
    ver_cost = float(pd.to_numeric(zero_df["t_review_s"], errors="coerce").mean()) if not zero_df.empty else 0.0

    _, h_up_m, _ = _stats(hitl_df, "t_upload_s")
    _, h_ai_m, _ = _stats(hitl_df, "t_ai_infer_s")
    _, h_rev_m, _ = _stats(hitl_df, "t_review_s")
    _, h_ed_m, _ = _stats(hitl_df, "t_edit_s")
    _, h_cf_m, _ = _stats(hitl_df, "t_confirm_s")

    summary_rows = [
        {"Chi_So": "So_Nguoi_Tham_Gia (N)", "Gia_Tri": int(df["participant_id"].nunique())},
        {"Chi_So": "Tong_Luot_Do_Manual", "Gia_Tri": len(manual_df)},
        {"Chi_So": "Tong_Luot_Do_AI_HITL", "Gia_Tri": len(hitl_df)},
        {"Chi_So": "Vi_Pham_Trung_Ho_So_Memory_Bias", "Gia_Tri": len(overlap_pairs)},
        {"Chi_So": "Manual_Median_s", "Gia_Tri": round(m_med, 2)},
        {"Chi_So": "Manual_Mean_SD_s", "Gia_Tri": f"{m_mean:.2f} +/- {m_sd:.2f}"},
        {"Chi_So": "HITL_Median_s", "Gia_Tri": round(h_med, 2)},
        {"Chi_So": "HITL_Mean_SD_s", "Gia_Tri": f"{h_mean:.2f} +/- {h_sd:.2f}"},
        {"Chi_So": "HITL_Stage_Breakdown_Mean_s", "Gia_Tri": f"Upload {h_up_m:.1f}s | AI {h_ai_m:.1f}s | Review {h_rev_m:.1f}s | Edit {h_ed_m:.1f}s | Confirm {h_cf_m:.1f}s"},
        {"Chi_So": "Tiet_Kiem_Thoi_Gian_Trung_Vi_%", "Gia_Tri": round(save_med, 2)},
        {"Chi_So": "Tiet_Kiem_Thoi_Gian_Trung_Binh_%", "Gia_Tri": round(save_mean, 2)},
        {"Chi_So": "Field_Level_Automation_%", "Gia_Tri": f"{field_auto:.2f}% ({f_tot - f_ed}/{f_tot})"},
        {"Chi_So": "So_O_Sua_Trung_Binh_Moi_Ho_So", "Gia_Tri": round(avg_edits, 2)},
        {"Chi_So": "Document_Zero_Edit_%", "Gia_Tri": f"{doc_auto:.2f}% ({zero_edit_docs}/{len(hitl_df)})"},
        {"Chi_So": "Chi_Phi_Ra_Soat_Zero_Edit_TB_s", "Gia_Tri": round(ver_cost, 2)},
        {"Chi_So": "Post_Manual_Accuracy_Independent_GT", "Gia_Tri": f"{m_ok}/{m_tot} ({m_ok/m_tot*100:.1f}%) | Verdict {m_vok}/{m_tot}" if m_tot else "N/A"},
        {"Chi_So": "Post_HITL_Accuracy_Independent_GT", "Gia_Tri": f"{h_ok}/{h_tot} ({h_ok/h_tot*100:.1f}%) | Verdict {h_vok}/{h_tot}" if h_tot else "N/A"},
    ]
    df_sum = pd.DataFrame(summary_rows)

    # Bảng chi tiết theo từng người tham gia
    p_rows = []
    for pid, grp in df.groupby("participant_id"):
        gm = grp[grp["mode"].astype(str).str.upper() == "MANUAL"]
        gh = grp[grp["mode"].astype(str).str.upper() == "AI_HITL"]
        pm_med, pm_mean, _ = _stats(gm)
        ph_med, ph_mean, _ = _stats(gh)
        psave = ((pm_med - ph_med) / pm_med * 100.0) if pm_med > 0 and ph_med > 0 else 0.0
        p_rows.append({
            "Participant_ID": pid,
            "Manual_Trials": len(gm),
            "Manual_Median_s": round(pm_med, 2),
            "Manual_Mean_s": round(pm_mean, 2),
            "HITL_Trials": len(gh),
            "HITL_Median_s": round(ph_med, 2),
            "HITL_Mean_s": round(ph_mean, 2),
            "Time_Saving_Median_%": round(psave, 2),
        })
    df_part = pd.DataFrame(p_rows)

    if save_outputs:
        df_sum.to_csv(SUMMARY_CSV, index=False, encoding="utf-8-sig")
        df_part.to_csv(PER_PARTICIPANT_CSV, index=False, encoding="utf-8-sig")
        if os.path.exists(DEMO_ARTIFACT_DIR):
            for p in [SUMMARY_CSV, PER_PARTICIPANT_CSV, log_csv]:
                if os.path.exists(p):
                    shutil.copy2(p, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(p)))

    print("\n" + "=" * 82)
    print("📊 TỔNG HỢP LOG ĐO KIỂM HITL CÔNG BẰNG (TỪ DỮ LIỆU THÔ)")
    print("=" * 82)
    for r in summary_rows:
        print(f"  • {r['Chi_So']:<38}: {r['Gia_Tri']}")
    print("=" * 82)
    return df_sum


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fair HITL Counterbalanced Protocol Manager")
    parser.add_argument("--init", action="store_true", help="Khởi tạo lịch phân công chéo & file log thô")
    parser.add_argument("--analyze", action="store_true", help="Phân tích và chấm điểm log thô độc lập")
    parser.add_argument("--dataset", choices=["ftest", "btest"], default="ftest", help="Bộ dữ liệu cho lịch đo")
    parser.add_argument("--participants", nargs="+", default=None, help="Danh sách mã người tham gia")
    args = parser.parse_args()

    if args.analyze:
        analyze_logs()
    else:
        init_protocol(participants=args.participants, dataset=args.dataset)
