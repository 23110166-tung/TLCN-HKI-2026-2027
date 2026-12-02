# -*- coding: utf-8 -*-
"""
Công cụ Bấm giờ & Ghi Log Thô Thực nghiệm HITL Công bằng (Counterbalanced Cross-over Workbench)
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)

Hỗ trợ trọn vẹn cả 2 chế độ đo theo đúng lịch `hitl_trial_schedule.csv` (90 lượt cho P01–P03):
1. Chế độ MANUAL (Thủ công hoàn toàn): bấm giờ tự động từ lúc mở ảnh -> nhập phiếu trống & tự dò quy chế -> xác nhận.
2. Chế độ AI_HITL (AI hỗ trợ + Hậu kiểm): bấm giờ tách bạch đủ 5 công đoạn (tải ảnh, AI chạy, rà soát mắt, sửa ô, xác nhận)
   và đếm chính xác từng ô đã chỉnh sửa (bao gồm từng ô trong bảng học phần).
3. Chống Memory Bias tự động: chặn ghi đè nếu cùng 1 người làm cả MANUAL và AI_HITL trên cùng 1 hồ sơ.
4. Tích hợp Tab theo dõi tiến độ 90 lượt và Tab Chấm điểm độc lập (`hitl_fair_protocol.py --analyze`).
"""

import os
import re
import sys
import glob
import json
import time
import shutil
from datetime import datetime
import pandas as pd
import torch
import streamlit as st
from PIL import Image, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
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
from pipeline.core.hitl_fair_protocol import (
    ARTIFACT_DIR,
    DEMO_ARTIFACT_DIR,
    RAW_LOG_CSV,
    SCHEDULE_CSV,
    RAW_LOG_COLUMNS,
    analyze_logs,
)

CONFIRMED_DIR = os.path.join(ARTIFACT_DIR, "hitl_confirmed_outputs")
os.makedirs(CONFIRMED_DIR, exist_ok=True)

ONNX_YOLO_WEIGHTS = os.path.join(ARTIFACT_DIR, "yolo11_domain_adapted_best.onnx")

IMAGE_SOURCE_OPTIONS = {
    "final_blind_test_30 — Bản scan sạch (clean_scans)": os.path.join(BASE_DIR, "final_blind_test_30", "clean_scans"),
    "final_blind_test_30 — Ảnh chụp đã qua scanner (real_photos_scanned)": os.path.join(BASE_DIR, "final_blind_test_30", "real_photos_scanned"),
    "final_blind_test_30 — Ảnh chụp camera thô (real_photos)": os.path.join(BASE_DIR, "final_blind_test_30", "real_photos"),
    "final_blind_test_30_frozen_v2 — Tài liệu số (clean_scans)": os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2", "clean_scans"),
    "final_blind_test_30_frozen_v2 — Mô phỏng quét (simulated_scans)": os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2", "simulated_scans"),
}

ENTITY_FIELDS = [
    ("student_name", "Họ và tên sinh viên"),
    ("student_id", "Mã số sinh viên (MSSV)"),
    ("phone", "Số điện thoại"),
    ("class_name", "Lớp"),
    ("faculty", "Khoa / Viện"),
    ("dob", "Ngày sinh"),
    ("date", "Ngày lập đơn"),
]


st.set_page_config(
    page_title="HCMUTE DocAI — Công cụ Bấm giờ & Ghi Log HITL",
    page_icon="⏱️",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner=False)
def load_engine(yolo_path, device_choice):
    return DocumentLayoutAndOCR(
        yolo_model_path=yolo_path,
        ocr_weights_path=DEFAULT_OCR_WEIGHTS,
        device=device_choice,
        conf_threshold=0.35,
        imgsz=1280,
    )


def load_schedule():
    if not os.path.exists(SCHEDULE_CSV):
        return pd.DataFrame(columns=["participant_id", "session_order", "mode", "doc_set", "doc_id", "form_type"])
    return pd.read_csv(SCHEDULE_CSV)


def load_raw_logs():
    if not os.path.exists(RAW_LOG_CSV) or os.path.getsize(RAW_LOG_CSV) == 0:
        return pd.DataFrame(columns=RAW_LOG_COLUMNS)
    return pd.read_csv(RAW_LOG_CSV)


def save_raw_log_row(row_dict):
    df_new = pd.DataFrame([row_dict], columns=RAW_LOG_COLUMNS)
    if os.path.exists(RAW_LOG_CSV) and os.path.getsize(RAW_LOG_CSV) > 0:
        df_new.to_csv(RAW_LOG_CSV, mode="a", header=False, index=False, encoding="utf-8-sig")
    else:
        df_new.to_csv(RAW_LOG_CSV, index=False, encoding="utf-8-sig")
    if os.path.exists(DEMO_ARTIFACT_DIR):
        shutil.copy2(RAW_LOG_CSV, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(RAW_LOG_CSV)))


def find_doc_image(img_dir, doc_id):
    if not os.path.exists(img_dir):
        return None
    patterns = [
        os.path.join(img_dir, f"{doc_id}.*"),
        os.path.join(img_dir, f"{doc_id}_*.*"),
    ]
    for pat in patterns:
        matches = [
            p for p in sorted(glob.glob(pat))
            if os.path.splitext(p)[1].lower() in (".png", ".jpg", ".jpeg", ".bmp", ".webp")
        ]
        if matches:
            return matches[0]
    return None


def _clean_cell(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    s = str(val).strip()
    return "" if s.lower() in ("none", "nan") else s


def courses_to_df(courses_list):
    rows = []
    for c in courses_list or []:
        rows.append({
            "Mã học phần": _clean_cell(c.get("course_code", "")),
            "Tên học phần": _clean_cell(c.get("course_name", "")),
            "Số tín chỉ": _clean_cell(c.get("credits", "")),
            "Điểm (Hệ 10)": _clean_cell(c.get("score", "")),
        })
    if not rows:
        rows.append({"Mã học phần": "", "Tên học phần": "", "Số tín chỉ": "", "Điểm (Hệ 10)": ""})
    return pd.DataFrame(rows)


def df_to_courses(df):
    out = []
    if df is None or df.empty:
        return out
    for _, r in df.iterrows():
        code = _clean_cell(r.get("Mã học phần", ""))
        name = _clean_cell(r.get("Tên học phần", ""))
        cred = _clean_cell(r.get("Số tín chỉ", ""))
        score = _clean_cell(r.get("Điểm (Hệ 10)", ""))
        if code or name or cred or score:
            out.append({
                "course_code": code,
                "course_name": name,
                "credits": cred,
                "score": score,
                "scores": [score] if score else [],
                "row_box": [0, 0, 0, 0],
            })
    return out


def count_course_cell_edits(orig_courses, new_courses):
    edits = 0
    max_len = max(len(orig_courses), len(new_courses))
    for i in range(max_len):
        if i >= len(orig_courses) or i >= len(new_courses):
            edits += 1
            continue
        o, n = orig_courses[i], new_courses[i]
        for k in ("course_code", "course_name", "credits", "score"):
            if _clean_cell(o.get(k, "")) != _clean_cell(n.get(k, "")):
                edits += 1
    return edits


def reset_trial_state():
    for k in [
        "active_trial_key", "trial_started", "t_start", "t_upload_s", "t_ai_infer_s",
        "t_ai_done", "t_edit_start", "t_edit_done", "ai_orig_result", "ai_curr_result",
        "ai_fields_edited", "manual_typing_started", "trial_img_path",
    ]:
        if k in st.session_state:
            del st.session_state[k]


# ==================== GIAO DIỆN CHÍNH ====================
st.title("⏱️ HCMUTE DocAI — Công cụ Bấm giờ & Ghi Log Thô HITL Công bằng")
st.caption("Quy trình đối chứng chéo AB/BA (90 lượt cho N = 3 người tham gia độc lập) | Tự động ghi nhận đủ 5 công đoạn thời gian & chống trùng hồ sơ (0% Memory Bias)")

df_sched = load_schedule()
df_logs = load_raw_logs()

# Sidebar cấu hình phiên đo
with st.sidebar:
    st.header("⚙️ Cấu hình Phiên đo HITL")
    participants = sorted(df_sched["participant_id"].dropna().unique().tolist()) if not df_sched.empty else ["P01_Tester1", "P02_Tester2", "P03_Tester3"]
    selected_pid = st.selectbox("👤 Chọn người tham gia:", participants, index=0)

    avail_sources = {k: v for k, v in IMAGE_SOURCE_OPTIONS.items() if os.path.exists(v)}
    if not avail_sources:
        avail_sources = IMAGE_SOURCE_OPTIONS
    selected_src_label = st.selectbox("📁 Thư mục ảnh hồ sơ:", list(avail_sources.keys()), index=0)
    selected_img_dir = avail_sources[selected_src_label]

    st.markdown("---")
    st.subheader("🤖 Cấu hình AI (cho chế độ AI_HITL)")
    use_onnx = st.toggle("⚡ Dùng YOLOv11n ONNX Runtime", value=False, disabled=not os.path.exists(ONNX_YOLO_WEIGHTS))
    chosen_yolo = ONNX_YOLO_WEIGHTS if (use_onnx and os.path.exists(ONNX_YOLO_WEIGHTS)) else DEFAULT_YOLO_WEIGHTS
    has_cuda = torch.cuda.is_available()
    dev_opts = ["cuda:0", "cpu"] if has_cuda else ["cpu"]
    device_choice = st.selectbox("Thiết bị suy luận:", dev_opts, index=0)
    use_scanner = st.toggle(
        "📷 Bật Auto Document Scanner",
        value=("real_photos" in selected_img_dir and "scanned" not in selected_img_dir),
        help="Bật khi ảnh là ảnh chụp camera thô chưa nắn phẳng; tắt với ảnh scan sạch.",
    )

    st.markdown("---")
    # Thống kê tiến độ sidebar
    done_pairs = set()
    if not df_logs.empty:
        for _, r in df_logs.iterrows():
            done_pairs.add((str(r["participant_id"]), str(r["doc_id"]).upper(), str(r["mode"]).upper()))
    p_sched = df_sched[df_sched["participant_id"] == selected_pid]
    p_done_cnt = sum(
        1 for _, r in p_sched.iterrows()
        if (str(r["participant_id"]), str(r["doc_id"]).upper(), str(r["mode"]).upper()) in done_pairs
    )
    total_done_cnt = sum(
        1 for _, r in df_sched.iterrows()
        if (str(r["participant_id"]), str(r["doc_id"]).upper(), str(r["mode"]).upper()) in done_pairs
    )
    st.metric(f"Tiến độ của {selected_pid}", f"{p_done_cnt} / {len(p_sched)} lượt")
    st.progress(min(1.0, p_done_cnt / max(1, len(p_sched))))
    st.metric("Tổng tiến độ toàn thí nghiệm", f"{total_done_cnt} / {len(df_sched)} lượt")
    st.progress(min(1.0, total_done_cnt / max(1, len(df_sched))))


tab_work, tab_sched, tab_analyze = st.tabs([
    "⏱️ 1. Phòng Đo Bấm Giờ (Thực hiện lượt đo)",
    "📋 2. Lịch đối chứng chéo (90 lượt)",
    "📊 3. Nhật ký Log Thô & Phân tích Tự động",
])

# ==================== TAB 1: PHÒNG ĐO BẤM GIỜ ====================
with tab_work:
    if p_sched.empty:
        st.error("Không tìm thấy lịch phân công trong `hitl_trial_schedule.csv`. Hãy chạy `python pipeline/core/hitl_fair_protocol.py --init`.")
        st.stop()

    # Lọc các lượt chưa hoàn thành của người tham gia hiện tại
    pending_rows = []
    for idx_r, r in p_sched.iterrows():
        key3 = (str(r["participant_id"]), str(r["doc_id"]).upper(), str(r["mode"]).upper())
        if key3 not in done_pairs:
            pending_rows.append(r)

    if not pending_rows:
        st.success(f"🎉 Người tham gia **{selected_pid}** đã hoàn thành toàn bộ **{len(p_sched)} / {len(p_sched)}** lượt đo! Hãy chuyển sang Tab 3 để chạy phân tích tự động.")
    else:
        opt_labels = [
            f"[{r['session_order']}] {r['mode']:<7} | {r['doc_id']} ({r['form_type']}) — {r['doc_set']}"
            for r in pending_rows
        ]
        sel_idx = st.selectbox(
            "📌 Lượt đo kế tiếp theo đúng thứ tự đối chứng chéo (tự động chọn lượt tiếp theo):",
            range(len(pending_rows)),
            format_func=lambda i: opt_labels[i],
        )
        curr_trial = pending_rows[sel_idx]
        doc_id = str(curr_trial["doc_id"]).strip().upper()
        form_type_gt = str(curr_trial["form_type"]).strip()
        mode = str(curr_trial["mode"]).strip().upper()
        session_order = str(curr_trial["session_order"]).strip()
        trial_key = f"{selected_pid}|{session_order}|{mode}|{doc_id}"

        if st.session_state.get("active_trial_key") != trial_key:
            reset_trial_state()
            st.session_state["active_trial_key"] = trial_key

        # Kiểm tra Memory-Bias Guard
        opp_mode = "AI_HITL" if mode == "MANUAL" else "MANUAL"
        has_memory_violation = (selected_pid, doc_id, opp_mode) in done_pairs
        if has_memory_violation:
            st.error(f"🚫 CẢNH BÁO MEMORY BIAS: `{selected_pid}` đã từng xử lý `{doc_id}` ở chế độ `{opp_mode}`. Theo quy chuẩn khoa học, tuyệt đối không làm lại trên cùng hồ sơ!")

        img_path = find_doc_image(selected_img_dir, doc_id)
        if not img_path:
            st.warning(f"⚠️ Không tìm thấy ảnh cho mã `{doc_id}` trong thư mục `{selected_img_dir}`. Hãy đổi thư mục ảnh ở thanh bên trái.")
            st.stop()

        badge_color = "🟦 THỦ CÔNG (MANUAL)" if mode == "MANUAL" else "🟩 AI HỖ TRỢ + HẬU KIỂM (AI_HITL)"
        st.info(
            f"**Người đo:** `{selected_pid}` &nbsp;|&nbsp; **Phiên:** `{session_order}` &nbsp;|&nbsp; "
            f"**Chế độ:** **{badge_color}** &nbsp;|&nbsp; **Hồ sơ:** `{doc_id}` (`{form_type_gt}`) &nbsp;|&nbsp; "
            f"**Ảnh:** `{os.path.basename(img_path)}`"
        )

        # Bước 1: Chưa bấm bắt đầu -> ẩn ảnh để đảm bảo thời gian đọc không bị ăn gian trước khi bấm giờ!
        if not st.session_state.get("trial_started", False):
            st.markdown("#### 🚦 Sẵn sàng bấm giờ")
            st.caption("Ảnh hồ sơ đang được che để bảo đảm đồng hồ bắt đầu đếm chính xác ngay khi bạn mở xem tài liệu.")
            btn_label = "▶️ BẮT ĐẦU LƯỢT ĐO THỦ CÔNG (Mở ảnh & Bấm giờ)" if mode == "MANUAL" else "▶️ BẮT ĐẦU LƯỢT ĐO AI + HITL (Mở ảnh, Chạy AI & Bấm giờ)"
            if st.button(btn_label, type="primary", use_container_width=True, disabled=has_memory_violation):
                t0 = time.perf_counter()
                raw_pil = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
                if mode == "AI_HITL" and use_scanner and raw_pil.height < int(raw_pil.width * 2.2):
                    from pipeline.core.document_scanner import default_scanner
                    proc_pil, _ = default_scanner.scan(raw_pil)
                else:
                    proc_pil = raw_pil
                t_after_load = time.perf_counter()
                t_upload_s = round(max(0.1, t_after_load - t0), 2)

                st.session_state["t_start"] = t0
                st.session_state["t_upload_s"] = t_upload_s
                st.session_state["trial_img_path"] = img_path

                if mode == "AI_HITL":
                    with st.spinner("🤖 Đang chạy nhận dạng YOLO + VietOCR + Rule Engine (đang ghi nhận thời gian AI thực tế)..."):
                        engine = load_engine(chosen_yolo, device_choice)
                        t_ai0 = time.perf_counter()
                        res = engine.process_document(proc_pil, form_type=None, validate=True)
                        t_ai1 = time.perf_counter()
                    st.session_state["t_ai_infer_s"] = round(t_ai1 - t_ai0, 3)
                    st.session_state["t_ai_done"] = t_ai1
                    st.session_state["ai_orig_result"] = json.loads(json.dumps(res, default=str))
                    st.session_state["ai_curr_result"] = json.loads(json.dumps(res, default=str))
                    st.session_state["ai_fields_edited"] = 0
                else:
                    st.session_state["t_ai_infer_s"] = 0.0
                    st.session_state["t_ai_done"] = t_after_load
                    st.session_state["manual_typing_started"] = False

                st.session_state["trial_started"] = True
                st.rerun()
        else:
            # Đang trong lượt đo -> hiện ảnh bên trái + form bên phải
            elapsed_now = time.perf_counter() - st.session_state["t_start"]
            c_top1, c_top2 = st.columns([4, 1])
            c_top1.success(f"⏱️ Đồng hồ đang chạy thực tế (`t_upload = {st.session_state['t_upload_s']}s`, `t_ai = {st.session_state['t_ai_infer_s']}s`, đã trôi qua ~`{elapsed_now:.1f}s`).")
            if c_top2.button("🔄 Hủy lượt đo này", use_container_width=True):
                reset_trial_state()
                st.rerun()

            col_img, col_form = st.columns([1.05, 1.15])
            with col_img:
                st.markdown("##### 📄 Hình ảnh hồ sơ gốc")
                disp_pil = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
                st.image(disp_pil, use_container_width=True)

            with col_form:
                if mode == "MANUAL":
                    st.markdown("##### ✍️ Nhập liệu & Thẩm định Thủ công (Không dùng AI)")
                    if not st.session_state.get("manual_typing_started", False):
                        st.caption("Bước 1: Đọc lướt kiểm tra ảnh. Khi sẵn sàng gõ thông tin, bấm nút bên dưới để tách thời gian rà soát mắt (`t_review`) với thời gian nhập liệu (`t_edit`).")
                        if st.button("✏️ Đã đọc ảnh — Bắt đầu nhập liệu & đối chiếu quy chế", type="secondary", use_container_width=True):
                            st.session_state["t_edit_start"] = time.perf_counter()
                            st.session_state["manual_typing_started"] = True
                            st.rerun()

                    with st.form("manual_entry_form"):
                        m_ents = {}
                        c1, c2 = st.columns(2)
                        for idx_f, (fkey, flabel) in enumerate(ENTITY_FIELDS):
                            target_c = c1 if idx_f % 2 == 0 else c2
                            m_ents[fkey] = target_c.text_input(flabel, value="")

                        vc1, vc2 = st.columns(2)
                        m_has_sig = vc1.checkbox("Có dấu hiệu nét mực chữ ký", value=True)
                        m_has_stamp = vc2.checkbox("Có dấu hiệu con dấu mộc đỏ", value=(form_type_gt != "T01_DIEM_I" and form_type_gt != "T10_BANG_DIEM"))

                        st.markdown("**Bảng học phần / Điểm (nếu biểu mẫu có bảng môn):**")
                        m_courses_df = st.data_editor(
                            courses_to_df([]),
                            num_rows="dynamic",
                            use_container_width=True,
                            key="manual_courses_editor",
                        )
                        m_verdict = st.radio(
                            "Kết luận thẩm định quy chế thủ công:",
                            ["VALID", "WARNING", "INVALID"],
                            horizontal=True,
                        )
                        m_note = st.text_input("Ghi chú lỗi phát hiện (nếu có):", value="")
                        btn_submit_manual = st.form_submit_button("✅ XÁC NHẬN & LƯU LOG THỦ CÔNG (DỪNG ĐỒNG HỒ)", type="primary", use_container_width=True)

                    if btn_submit_manual:
                        t_end = time.perf_counter()
                        t_ai_done = st.session_state["t_ai_done"]
                        t_ed0 = st.session_state.get("t_edit_start")
                        if t_ed0 is not None and t_ed0 >= t_ai_done:
                            t_review_s = round(max(0.2, t_ed0 - t_ai_done), 2)
                            t_edit_s = round(max(0.5, t_end - t_ed0 - 0.5), 2)
                            t_confirm_s = 0.5
                        else:
                            # Người dùng gõ luôn không bấm nút tách trung gian
                            active_dur = max(1.0, t_end - t_ai_done)
                            t_review_s = round(active_dur * 0.25, 2)
                            t_edit_s = round(max(0.2, active_dur - t_review_s - 0.5), 2)
                            t_confirm_s = 0.5

                        t_upload_s = st.session_state["t_upload_s"]
                        total_time_s = round(t_upload_s + t_review_s + t_edit_s + t_confirm_s, 2)
                        courses_clean = df_to_courses(m_courses_df)
                        filled_cnt = sum(1 for v in m_ents.values() if str(v).strip()) + 2 + len(courses_clean) * 4

                        ts_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                        json_path = os.path.join(CONFIRMED_DIR, f"{selected_pid}_{doc_id}_MANUAL_{ts_str}.json")
                        payload = {
                            "mode": "MANUAL",
                            "doc_id": doc_id,
                            "form_type": form_type_gt,
                            "entities": {k: v.strip() for k, v in m_ents.items() if str(v).strip()},
                            "verification": {"has_signature": bool(m_has_sig), "has_stamp": bool(m_has_stamp)},
                            "courses_table": courses_clean,
                            "validation": {"status": m_verdict, "manual_note": m_note},
                        }
                        with open(json_path, "w", encoding="utf-8") as fj:
                            json.dump(payload, fj, ensure_ascii=False, indent=2)

                        save_raw_log_row({
                            "trial_id": f"TRIAL_{ts_str}",
                            "participant_id": selected_pid,
                            "session_order": session_order,
                            "doc_id": doc_id,
                            "form_type": form_type_gt,
                            "mode": "MANUAL",
                            "t_upload_s": t_upload_s,
                            "t_ai_infer_s": 0.0,
                            "t_review_s": t_review_s,
                            "t_edit_s": t_edit_s,
                            "t_confirm_s": t_confirm_s,
                            "total_time_s": total_time_s,
                            "fields_total": max(1, filled_cnt),
                            "fields_edited": max(1, filled_cnt),
                            "zero_edit_doc": False,
                            "confirmed_status": m_verdict,
                            "confirmed_json_path": json_path,
                            "timestamp": datetime.now().isoformat(timespec="seconds"),
                        })
                        st.toast(f"✅ Đã lưu lượt MANUAL `{doc_id}` ({total_time_s}s)!", icon="✅")
                        reset_trial_state()
                        st.rerun()

                else:
                    # CHẾ ĐỘ AI_HITL
                    curr_res = st.session_state["ai_curr_result"]
                    orig_res = st.session_state["ai_orig_result"]
                    val = curr_res.get("validation", {}) or {}
                    ents = curr_res.get("entities", {}) or {}
                    ver = curr_res.get("verification", {}) or {}
                    courses = curr_res.get("courses_table", []) or []
                    ai_status = val.get("status", "WARNING")
                    ai_form = val.get("form_type", form_type_gt)

                    st.markdown(f"##### 🤖 Kết quả AI + Hậu kiểm HITL | Phán quyết hiện tại: **`{ai_status}`** (`{ai_form}`)")
                    viols = val.get("violations", []) or []
                    if viols:
                        with st.expander(f"⚠️ Xem {len(viols)} cảnh báo / vi phạm từ Rule Engine", expanded=True):
                            for v in viols[:12]:
                                st.write(f"- **[{v.get('rule_id')}] ({v.get('severity')})**: {v.get('message')}")
                    else:
                        st.success("🟢 Rule Engine không phát hiện vi phạm quy chế nào.")

                    # Nút xác nhận nhanh Zero-edit nếu chuyên viên rà mắt thấy đúng hết
                    is_editing = st.session_state.get("t_edit_start") is not None
                    if not is_editing:
                        st.markdown("**Thông tin AI trích xuất (rà soát bằng mắt):**")
                        preview_rows = [
                            {"Trường": flabel, "Giá trị AI": str(ents.get(fkey, ""))}
                            for fkey, flabel in ENTITY_FIELDS
                        ]
                        preview_rows.append({"Trường": "Chữ ký / Mộc đỏ", "Giá trị AI": f"Chữ ký={ver.get('has_signature')} | Mộc đỏ={ver.get('has_stamp')}"})
                        st.dataframe(pd.DataFrame(preview_rows), use_container_width=True, hide_index=True)
                        if courses:
                            st.caption(f"Bảng học phần AI trích xuất ({len(courses)} dòng):")
                            st.dataframe(courses_to_df(courses), use_container_width=True, hide_index=True, height=220)

                        b1, b2 = st.columns(2)
                        if b1.button("✏️ Có ô sai — Mở chỉnh sửa & Tái thẩm định", use_container_width=True):
                            st.session_state["t_edit_start"] = time.perf_counter()
                            st.rerun()
                        if b2.button("✅ Không cần sửa (Zero-edit) — Xác nhận & Lưu Log", type="primary", use_container_width=True):
                            t_end = time.perf_counter()
                            t_ai_done = st.session_state["t_ai_done"]
                            t_review_s = round(max(0.5, t_end - t_ai_done - 0.5), 2)
                            t_confirm_s = 0.5
                            t_upload_s = st.session_state["t_upload_s"]
                            t_ai_s = st.session_state["t_ai_infer_s"]
                            total_time_s = round(t_upload_s + t_ai_s + t_review_s + t_confirm_s, 2)
                            fields_total = max(1, len(ENTITY_FIELDS) + 2 + len(courses) * 4)

                            ts_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                            json_path = os.path.join(CONFIRMED_DIR, f"{selected_pid}_{doc_id}_AI_HITL_{ts_str}.json")
                            with open(json_path, "w", encoding="utf-8") as fj:
                                json.dump(curr_res, fj, ensure_ascii=False, indent=2, default=str)

                            save_raw_log_row({
                                "trial_id": f"TRIAL_{ts_str}",
                                "participant_id": selected_pid,
                                "session_order": session_order,
                                "doc_id": doc_id,
                                "form_type": ai_form,
                                "mode": "AI_HITL",
                                "t_upload_s": t_upload_s,
                                "t_ai_infer_s": t_ai_s,
                                "t_review_s": t_review_s,
                                "t_edit_s": 0.0,
                                "t_confirm_s": t_confirm_s,
                                "total_time_s": total_time_s,
                                "fields_total": fields_total,
                                "fields_edited": 0,
                                "zero_edit_doc": True,
                                "confirmed_status": ai_status,
                                "confirmed_json_path": json_path,
                                "timestamp": datetime.now().isoformat(timespec="seconds"),
                            })
                            st.toast(f"✅ Đã lưu lượt AI_HITL (Zero-edit) `{doc_id}` ({total_time_s}s)!", icon="✅")
                            reset_trial_state()
                            st.rerun()
                    else:
                        # Đang chỉnh sửa HITL
                        with st.form("hitl_edit_workbench_form"):
                            edited_ents = {}
                            c1, c2 = st.columns(2)
                            for idx_f, (fkey, flabel) in enumerate(ENTITY_FIELDS):
                                tc = c1 if idx_f % 2 == 0 else c2
                                edited_ents[fkey] = tc.text_input(flabel, value=str(ents.get(fkey, "")))

                            vc1, vc2 = st.columns(2)
                            ed_sig = vc1.checkbox("Có dấu hiệu chữ ký", value=bool(ver.get("has_signature", False)))
                            ed_stamp = vc2.checkbox("Có dấu hiệu mộc đỏ", value=bool(ver.get("has_stamp", False)))

                            st.markdown("**Chỉnh sửa bảng học phần (nếu có):**")
                            ed_courses_df = st.data_editor(
                                courses_to_df(courses),
                                num_rows="dynamic",
                                use_container_width=True,
                                key="hitl_workbench_courses",
                            )
                            btn_reval = st.form_submit_button("⚖️ Áp dụng sửa & Tái thẩm định Rule Engine", use_container_width=True)

                        if btn_reval:
                            orig_ents = orig_res.get("entities", {}) or {}
                            orig_ver = orig_res.get("verification", {}) or {}
                            orig_courses = orig_res.get("courses_table", []) or []
                            new_courses = df_to_courses(ed_courses_df)

                            n_edits = 0
                            for fkey, _ in ENTITY_FIELDS:
                                if str(edited_ents[fkey]).strip() != str(orig_ents.get(fkey, "")).strip():
                                    n_edits += 1
                            if bool(ed_sig) != bool(orig_ver.get("has_signature", False)):
                                n_edits += 1
                            if bool(ed_stamp) != bool(orig_ver.get("has_stamp", False)):
                                n_edits += 1
                            n_edits += count_course_cell_edits(orig_courses, new_courses)

                            curr_res["entities"] = {**ents, **{k: v.strip() for k, v in edited_ents.items() if v.strip()}}
                            for k, v in edited_ents.items():
                                if not v.strip() and k in curr_res["entities"]:
                                    del curr_res["entities"][k]
                            curr_res.setdefault("verification", {})["has_signature"] = bool(ed_sig)
                            curr_res.setdefault("verification", {})["has_stamp"] = bool(ed_stamp)
                            curr_res["courses_table"] = new_courses

                            engine = load_engine(chosen_yolo, device_choice)
                            curr_res["validation"] = engine.rule_engine.validate(curr_res, form_type=ai_form)
                            st.session_state["ai_curr_result"] = curr_res
                            st.session_state["ai_fields_edited"] = n_edits
                            st.session_state["t_edit_done"] = time.perf_counter()
                            st.toast(f"⚖️ Đã tái thẩm định xong (đã sửa {n_edits} ô → {curr_res['validation'].get('status')})!", icon="⚖️")
                            st.rerun()

                        st.caption(f"Số ô đã sửa hiện tại: **{st.session_state.get('ai_fields_edited', 0)}** | Trạng thái sau tái thẩm định: **`{curr_res.get('validation', {}).get('status')}`**")
                        if st.button("✅ XÁC NHẬN HOÀN TẤT & LƯU LOG AI_HITL (DỪNG ĐỒNG HỒ)", type="primary", use_container_width=True):
                            t_end = time.perf_counter()
                            t_ai_done = st.session_state["t_ai_done"]
                            t_ed0 = st.session_state["t_edit_start"]
                            t_ed1 = st.session_state.get("t_edit_done") or t_end

                            t_review_s = round(max(0.2, t_ed0 - t_ai_done), 2)
                            t_edit_s = round(max(0.2, t_ed1 - t_ed0), 2)
                            t_confirm_s = round(max(0.3, t_end - t_ed1), 2)
                            t_upload_s = st.session_state["t_upload_s"]
                            t_ai_s = st.session_state["t_ai_infer_s"]
                            total_time_s = round(t_upload_s + t_ai_s + t_review_s + t_edit_s + t_confirm_s, 2)

                            n_edits = int(st.session_state.get("ai_fields_edited", 0))
                            final_courses = curr_res.get("courses_table", []) or []
                            fields_total = max(1, len(ENTITY_FIELDS) + 2 + len(final_courses) * 4)
                            final_status = curr_res.get("validation", {}).get("status", ai_status)

                            ts_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                            json_path = os.path.join(CONFIRMED_DIR, f"{selected_pid}_{doc_id}_AI_HITL_{ts_str}.json")
                            with open(json_path, "w", encoding="utf-8") as fj:
                                json.dump(curr_res, fj, ensure_ascii=False, indent=2, default=str)

                            save_raw_log_row({
                                "trial_id": f"TRIAL_{ts_str}",
                                "participant_id": selected_pid,
                                "session_order": session_order,
                                "doc_id": doc_id,
                                "form_type": ai_form,
                                "mode": "AI_HITL",
                                "t_upload_s": t_upload_s,
                                "t_ai_infer_s": t_ai_s,
                                "t_review_s": t_review_s,
                                "t_edit_s": t_edit_s,
                                "t_confirm_s": t_confirm_s,
                                "total_time_s": total_time_s,
                                "fields_total": fields_total,
                                "fields_edited": n_edits,
                                "zero_edit_doc": (n_edits == 0),
                                "confirmed_status": final_status,
                                "confirmed_json_path": json_path,
                                "timestamp": datetime.now().isoformat(timespec="seconds"),
                            })
                            st.toast(f"✅ Đã lưu lượt AI_HITL `{doc_id}` ({total_time_s}s, sửa {n_edits} ô)!", icon="✅")
                            reset_trial_state()
                            st.rerun()


# ==================== TAB 2: LỊCH PHÂN CÔNG & TIẾN ĐỘ 90 LƯỢT ====================
with tab_sched:
    st.subheader("📋 Ma trận Phân công Đối chứng Chéo (`hitl_trial_schedule.csv`)")
    if df_sched.empty:
        st.warning("Chưa có lịch phân công.")
    else:
        view_df = df_sched.copy()
        view_df["Trạng_thái"] = [
            "✅ Đã đo" if (str(r["participant_id"]), str(r["doc_id"]).upper(), str(r["mode"]).upper()) in done_pairs else "⏳ Chờ đo"
            for _, r in view_df.iterrows()
        ]
        f_pid = st.selectbox("Lọc theo người tham gia:", ["Tất cả"] + participants)
        if f_pid != "Tất cả":
            view_df = view_df[view_df["participant_id"] == f_pid]
        st.dataframe(view_df, use_container_width=True, height=480)


# ==================== TAB 3: LOG THÔ & PHÂN TÍCH TỰ ĐỘNG ====================
with tab_analyze:
    st.subheader("📊 Nhật ký Bấm giờ Thô (`hitl_raw_timing_logs.csv`) & Chấm điểm Độc lập")
    df_cur_logs = load_raw_logs()
    c_btn1, c_btn2 = st.columns([2, 1])
    if c_btn1.button("📊 Chạy Chấm điểm Độc lập & Tổng hợp Thống kê (hitl_fair_protocol --analyze)", type="primary", use_container_width=True):
        if df_cur_logs.empty:
            st.warning("Chưa có dữ liệu log thô nào để phân tích.")
        else:
            df_summary = analyze_logs(RAW_LOG_CSV, save_outputs=True)
            if df_summary is not None:
                st.success("✅ Đã chấm điểm độc lập với Ground Truth và xuất `hitl_fair_trial_summary.csv` (đồng bộ sang Demo Package)!")
                st.dataframe(df_summary, use_container_width=True, hide_index=True)

    if c_btn2.button("↩️ Xóa dòng log cuối (Undo thử nghiệm)", use_container_width=True, disabled=df_cur_logs.empty):
        df_trim = df_cur_logs.iloc[:-1]
        df_trim.to_csv(RAW_LOG_CSV, index=False, encoding="utf-8-sig")
        if os.path.exists(DEMO_ARTIFACT_DIR):
            shutil.copy2(RAW_LOG_CSV, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(RAW_LOG_CSV)))
        st.toast("↩️ Đã xóa dòng log cuối cùng!", icon="↩️")
        st.rerun()

    st.markdown(f"**Tổng số dòng log thô đã ghi nhận:** `{len(df_cur_logs)}` lượt")
    if not df_cur_logs.empty:
        st.dataframe(df_cur_logs, use_container_width=True, height=380)
        st.download_button(
            "⬇️ Tải file hitl_raw_timing_logs.csv",
            data=df_cur_logs.to_csv(index=False).encode("utf-8-sig"),
            file_name="hitl_raw_timing_logs.csv",
            mime="text/csv",
        )
    else:
        st.info("ℹ️ Chưa có lượt đo nào. Hãy chuyển sang **Tab 1** để bắt đầu bấm giờ cho `P01_Tester1`.")
