# -*- coding: utf-8 -*-
"""
HCMUTE DocAI – Ứng dụng Web Nhận dạng, Trích xuất & Thẩm định Đơn học vụ & Bảng điểm Sinh viên
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)
Tiểu luận chuyên ngành AI - HKI 2026-2027

GVHD: TS. Bùi Mạnh Quân
Sinh viên thực hiện:
  - Nguyễn Bách Tùng (MSSV: 23110166) - Nhóm trưởng
  - Nguyễn Hưng Nguyên (MSSV: 23110035)
  - Trần Cẩm Long (MSSV: 23110122)
"""

import os
import sys
import time
import json
import glob
import importlib
import numpy as np
import pandas as pd
from PIL import Image
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import pipeline.core.rule_engine
importlib.reload(pipeline.core.rule_engine)
import pipeline.core.inference_engine
importlib.reload(pipeline.core.inference_engine)

from pipeline.core.inference_engine import (
    DocumentLayoutAndOCR,
    DOMAIN_ADAPTED_V2_YOLO_WEIGHTS,
    DOMAIN_ADAPTED_V2_ONNX_WEIGHTS,
    DOMAIN_ADAPTED_YOLO_WEIGHTS,
    SYNTHETIC_YOLO_WEIGHTS,
    DEFAULT_YOLO_WEIGHTS,
    DEFAULT_OCR_WEIGHTS,
    STATUS_COLORS
)
from pipeline.core.rule_engine import AcademicRuleEngine, FORM_REQUIREMENTS, SCHOOL_NAME
from pipeline.core.ontology import CLASS_NAMES, CLASS_MAP, CLASS_COLORS

# =====================================================================
# 1. CẤU HÌNH TRANG STREAMLIT & GIAO DIỆN HỌC THUẬT HCMUTE
# =====================================================================
st.set_page_config(
    page_title="HCMUTE DocAI – Thẩm định Đơn học vụ & Bảng điểm",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS cho phong cách hiện đại, học thuật với gam màu xanh Navy HCMUTE (#1B365D)
st.markdown("""
<style>
    /* Header & Branding */
    .hcmute-header {
        background: linear-gradient(135deg, #1B365D 0%, #2E4A7D 70%, #0072CE 100%);
        color: white;
        padding: 24px 30px;
        border-radius: 12px;
        margin-bottom: 24px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    .hcmute-header h1 {
        color: #FFFFFF !important;
        font-size: 26px !important;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.3px;
    }
    .hcmute-header h3 {
        color: #E2EDF8 !important;
        font-size: 15px !important;
        font-weight: 500;
        margin: 0 0 10px 0;
    }
    .hcmute-header .badge-container {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
    }
    .hcmute-badge {
        background: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        color: #FFFFFF;
        font-weight: 500;
    }

    /* Metric Cards */
    .metric-card {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 16px 20px;
        border: 1px solid #E5E9F0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        text-align: center;
    }
    .metric-card .title {
        font-size: 13px;
        color: #6C7A89;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .metric-card .value {
        font-size: 26px;
        font-weight: 700;
        color: #1B365D;
    }

    /* Status Badges */
    .status-valid {
        background-color: #E6F7E9;
        color: #1E7E34;
        border: 1px solid #28A745;
        padding: 8px 18px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 16px;
        display: inline-block;
    }
    .status-warning {
        background-color: #FFF8E6;
        color: #B7791F;
        border: 1px solid #E2A03F;
        padding: 8px 18px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 16px;
        display: inline-block;
    }
    .status-invalid {
        background-color: #FDE8E8;
        color: #C53030;
        border: 1px solid #DC3545;
        padding: 8px 18px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 16px;
        display: inline-block;
    }

    /* Entity Data Card */
    .entity-box {
        background-color: #F8FAFC;
        border-left: 4px solid #2E4A7D;
        padding: 14px 18px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

# Banner tiêu đề trường & thông tin đề tài
st.markdown(f"""
<div class="hcmute-header">
    <h1>🎓 {SCHOOL_NAME}</h1>
    <h3>HỆ THỐNG NHẬN DẠNG, TRÍCH XUẤT VÀ KIỂM TRA TÍNH HỢP LỆ CỦA THÔNG TIN TỪ ĐƠN HỌC VỤ & BẢNG ĐIỂM BẰNG HỌC SÂU</h3>
    <div class="badge-container">
        <span class="hcmute-badge">🏛️ Khoa CNTT - Bộ môn Trí tuệ Nhân tạo</span>
        <span class="hcmute-badge">👨‍🏫 GVHD: TS. Bùi Mạnh Quân</span>
        <span class="hcmute-badge">👥 Nhóm SV: Nguyễn Bách Tùng (23110166), Nguyễn Hưng Nguyên, Trần Cẩm Long</span>
        <span class="hcmute-badge">🚀 YOLOv11 + VietOCR + Academic Rule Engine</span>
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================================
# 2. KHỞI TẠO VÀ CACHE MÔ HÌNH HỌC SÂU (YOLOV11 + VIETOCR)
# =====================================================================
@st.cache_resource(show_spinner=False)
def get_inference_engine(yolo_weight_path, conf_threshold, device, engine_version="v2.7.2_mssv_1x_2x"):
    """Nạp mô hình 1 lần duy nhất vào bộ nhớ RAM/VRAM để tăng tốc suy luận."""
    engine = DocumentLayoutAndOCR(
        yolo_model_path=yolo_weight_path,
        ocr_model_name="vgg_transformer",
        ocr_weights_path=DEFAULT_OCR_WEIGHTS,
        device=device,
        conf_threshold=conf_threshold,
        imgsz=1280
    )
    return engine


# =====================================================================
# 3. SIDEBAR CẤU HÌNH & CHỌN NGUỒN DỮ LIỆU ĐẦU VÀO
# =====================================================================
with st.sidebar:
    st.header("⚙️ Cấu hình Hệ thống")

    if st.button("🔄 Tải lại mô hình & Xóa bộ nhớ đệm (Clear Cache)", use_container_width=True):
        st.cache_resource.clear()
        if "inference_result" in st.session_state:
            del st.session_state["inference_result"]
        if "last_processed_file" in st.session_state:
            del st.session_state["last_processed_file"]
        st.rerun()

    # 1. Chọn Trọng số YOLO
    yolo_options = {}
    if os.path.exists(DOMAIN_ADAPTED_V2_YOLO_WEIGHTS):
        yolo_options["YOLOv11 Domain-Adapted v2 (Kéo mAP lên 34.72% - Khuyên dùng)"] = DOMAIN_ADAPTED_V2_YOLO_WEIGHTS
    if os.path.exists(DOMAIN_ADAPTED_YOLO_WEIGHTS) and DOMAIN_ADAPTED_YOLO_WEIGHTS != DOMAIN_ADAPTED_V2_YOLO_WEIGHTS:
        yolo_options["YOLOv11 Domain-Adapted v1"] = DOMAIN_ADAPTED_YOLO_WEIGHTS
    if os.path.exists(SYNTHETIC_YOLO_WEIGHTS):
        yolo_options["YOLOv11 Synthetic Baseline (Stage 2 - 98.6% mAP)"] = SYNTHETIC_YOLO_WEIGHTS

    if not yolo_options:
        yolo_options["Mặc định (yolo11n.pt)"] = "yolo11n.pt"

    if not os.path.exists(DEFAULT_OCR_WEIGHTS):
        st.warning("⚠️ Chưa tìm thấy file `vietocr_hcmute_finetuned.pth` trong `HCMUTE_VietOCR_Finetuned_Artifacts/`. Hãy xem hướng dẫn tải trọng số trong `HUONG_DAN_CAI_DAT.md`.")

    selected_yolo_name = st.selectbox(
        "Mô hình YOLOv11 Layout Detection:",
        options=list(yolo_options.keys()),
        index=0
    )
    chosen_yolo_path = yolo_options[selected_yolo_name]

    # 1.1 Toggle chọn Engine suy luận: PyTorch Native vs ONNX Runtime
    enable_onnx = st.toggle(
        "⚡ Kích hoạt ONNX Runtime (.onnx)",
        value=False,
        help="Chuyển đổi giữa PyTorch Native (.pt) và ONNX Runtime (.onnx).\n- ONNX Runtime tối ưu hóa đồ thị tĩnh, tăng tốc 1.2x - 2.5x và giảm đáng kể độ trễ trên máy tính văn phòng (CPU).\n- PyTorch Native phù hợp cho huấn luyện và kiểm thử động."
    )
    if enable_onnx:
        onnx_candidate = chosen_yolo_path.rsplit(".", 1)[0] + ".onnx"
        if os.path.exists(onnx_candidate):
            chosen_yolo_path = onnx_candidate
        elif os.path.exists(DOMAIN_ADAPTED_V2_ONNX_WEIGHTS):
            chosen_yolo_path = DOMAIN_ADAPTED_V2_ONNX_WEIGHTS
        try:
            import onnxruntime as _ort
            _ort_ver = _ort.__version__
        except Exception:
            _ort_ver = "N/A"
        st.caption(f"🚀 **Engine:** `ONNX Runtime {_ort_ver} (.onnx)` | Tối ưu hóa đồ thị suy luận")
    else:
        try:
            import torch as _t_ver
            _pt_ver = _t_ver.__version__.split("+")[0]
        except Exception:
            _pt_ver = "N/A"
        st.caption(f"🔥 **Engine:** `PyTorch Native {_pt_ver} (.pt)` | Mô hình dynamic tensor gốc")

    # 2. Ngưỡng tin cậy (Confidence)
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        conf_thresh = st.slider("Ngưỡng tin cậy (Confidence):", min_value=0.15, max_value=0.85, value=0.35, step=0.05)
    with col_c2:
        try:
            import torch as _torch
            _has_cuda = _torch.cuda.is_available()
        except Exception:
            _has_cuda = False
        _dev_opts = ["cuda:0", "cpu"] if _has_cuda else ["cpu", "cuda:0"]
        device_choice = st.selectbox("Thiết bị:", _dev_opts, index=0)

    # 3. Loại biểu mẫu học vụ (Hoặc Tự suy luận)
    form_type_options = ["Tự động suy luận từ nội dung (Auto-detect)"] + list(FORM_REQUIREMENTS.keys())
    selected_form_raw = st.selectbox("Loại biểu mẫu học vụ:", options=form_type_options, index=0)
    selected_form_code = None if selected_form_raw.startswith("Tự động") else selected_form_raw

    st.markdown("---")
    st.header("📂 Nguồn Dữ liệu Kiểm thử")

    input_mode = st.radio(
        "Phương thức cấp dữ liệu:",
        ["Chọn mẫu kiểm thử thực tế có sẵn", "Tải ảnh từ máy tính (Upload)"],
        index=0
    )

    sample_image_path = None
    uploaded_image_file = None

    if input_mode == "Chọn mẫu kiểm thử thực tế có sẵn":
        def _load_manifest_type_map(manifest_path):
            tmap = {}
            if os.path.exists(manifest_path):
                try:
                    with open(manifest_path, "r", encoding="utf-8") as mf:
                        mdata = json.load(mf)
                    for item in mdata.get("samples", []):
                        sid = str(item.get("sample_id", "")).strip()
                        tid = str(item.get("type_id", "")).strip()
                        if sid and tid:
                            tmap[sid] = tid
                except Exception:
                    pass
            return tmap

        demo_dir = os.path.join(BASE_DIR, "demo_samples")
        btest_clean_dir = os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2", "clean_scans")
        ftest_clean_dir = os.path.join(BASE_DIR, "final_blind_test_30", "clean_scans")
        btest_tmap = _load_manifest_type_map(os.path.join(BASE_DIR, "final_blind_test_30_frozen_v2", "final_test_manifest.json"))
        ftest_tmap = _load_manifest_type_map(os.path.join(BASE_DIR, "final_blind_test_30", "final_test_manifest.json"))
        all_tmap = {**ftest_tmap, **btest_tmap}

        cat_options = []
        if os.path.exists(demo_dir) and (glob.glob(os.path.join(demo_dir, "*.png")) or glob.glob(os.path.join(demo_dir, "*.jpg"))):
            cat_options.append("🎯 Hồ sơ Demo Bảo vệ Hội đồng (demo_samples)")
        if os.path.exists(btest_clean_dir) and glob.glob(os.path.join(btest_clean_dir, "*.png")):
            cat_options.append("🧪 Tập kiểm thử mù độc lập v2 (30 hồ sơ BTEST_001–030)")
        if os.path.exists(ftest_clean_dir) and glob.glob(os.path.join(ftest_clean_dir, "*.png")):
            cat_options.append("🧪 Tập kiểm thử 30 hồ sơ FTEST_001–030 (Bản sạch)")
        cat_options.extend([
            "📄 Ảnh quét Scan sạch (Đầy đủ 10 nhóm T01–T10 & Bảng điểm)",
            "📱 Ảnh chụp Camera thực tế (Smartphone - 17 ảnh test)",
        ])

        sample_category = st.selectbox(
            "Nhóm mẫu biểu mẫu (Ưu tiên Demo & Bản quét Scan sạch):",
            cat_options,
            index=0,
        )

        GROUP_FILTERS = {
            "Tất cả (10 nhóm T01–T10)": None,
            "T01 - Điểm I": ("diem_i", "T01_DIEM_I"),
            "T02 - Học 2 CTĐT": ("hoc2ctdt", "T02_HOC_2CTDT"),
            "T03 - Chuyển hệ": ("chuyen_he", "T03_CHUYEN_HE"),
            "T04 - Chuyển điểm (2018)": ("chuyen_diem_2018", "T04_CHUYEN_DIEM"),
            "T05 - Bảo lưu": ("bao_luu", "T05_BAO_LUU"),
            "T06 - Bản sao sổ gốc": ("ban_sao", "T06_BAN_SAO_SO_GOC"),
            "T07 - Chuyển điểm NN": ("chuyen_diem_nn", "T07_CHUYEN_DIEM_NN"),
            "T08 - Học môn thay thế": ("thay_the_mon", "T08_THAY_THE_MON"),
            "T09 - Miễn thi": ("mien_thi", "T09_MIEN_THI"),
            "T10 - Bảng điểm Portal": ("transcript", "Academic_Transcript", "T10_BANG_DIEM"),
        }

        def _match_group(filepath, prefixes):
            if not prefixes:
                return True
            bn = os.path.basename(filepath)
            stem = os.path.splitext(bn)[0]
            tid = all_tmap.get(stem, "")
            return any((p.lower() in bn.lower()) or (tid and p.lower() == tid.lower()) for p in prefixes)

        if "Demo Bảo vệ" in sample_category:
            demo_files = sorted(
                glob.glob(os.path.join(demo_dir, "*.png")) + glob.glob(os.path.join(demo_dir, "*.jpg"))
            )
            DEMO_LABELS = {
                "BTEST_002.png": "BTEST_002.png — T01 Đơn điểm I (Cảnh báo [R4D] mã suy luận KB → HITL)",
                "BTEST_025.png": "BTEST_025.png — T09 Đơn miễn thi (Hợp lệ - VALID)",
                "BTEST_020.png": "BTEST_020.png — T07 Gài lỗi MSSV 7 số (Chặn INVALID)",
                "FTEST_021.png": "FTEST_021.png — T07 Gài lỗi MSSV 7 số bản sạch (Chặn INVALID)",
                "FTEST_021_IMG_3008.jpg": "FTEST_021_IMG_3008.jpg — T07 Ảnh chụp giấy thật (MANUAL bỏ sót 2/2)",
                "BTEST_028.png": "BTEST_028.png — T10 Bảng điểm 18 môn (VALID)",
                "transcript_sample_046.png": "transcript_sample_046.png — T10 Bảng điểm Portal 35 môn (VALID)",
            }
            sample_map = {DEMO_LABELS.get(os.path.basename(f), os.path.basename(f)): f for f in demo_files}
            if sample_map:
                chosen_sample_name = st.selectbox(
                    f"Chọn kịch bản Demo ({len(sample_map)} tệp sẵn sàng):",
                    list(sample_map.keys()),
                    index=0,
                )
                sample_image_path = sample_map[chosen_sample_name]
        elif "BTEST_001–030" in sample_category or "FTEST_001–030" in sample_category:
            target_dir = btest_clean_dir if "BTEST" in sample_category else ftest_clean_dir
            tag_label = "BTEST" if "BTEST" in sample_category else "FTEST"
            blind_files = sorted(glob.glob(os.path.join(target_dir, "*.png")))
            chosen_group = st.selectbox("Lọc theo nhóm biểu mẫu:", list(GROUP_FILTERS.keys()), index=0)
            filtered_files = [f for f in blind_files if _match_group(f, GROUP_FILTERS[chosen_group])]
            sample_map = {}
            for f in filtered_files:
                bn = os.path.basename(f)
                tid = all_tmap.get(os.path.splitext(bn)[0], "")
                lbl = f"{bn} ({tid})" if tid else bn
                sample_map[lbl] = f
            if sample_map:
                chosen_sample_name = st.selectbox(
                    f"Chọn hồ sơ độc lập ({len(sample_map)} mẫu {tag_label}):",
                    list(sample_map.keys()),
                    index=0,
                )
                sample_image_path = sample_map[chosen_sample_name]
            else:
                st.warning("Không có mẫu nào khớp nhóm đã chọn.")
        elif "Scan sạch" in sample_category:
            clean_forms = sorted(glob.glob(os.path.join(BASE_DIR, "dataset_yolo", "images", "test", "*.*")))
            if not clean_forms and os.path.exists(btest_clean_dir):
                # Trong gói đóng gói di động (Demo Package), dùng bộ 30 bản sạch BTEST phủ đủ T01–T10
                clean_forms = sorted(glob.glob(os.path.join(btest_clean_dir, "*.png")))
            clean_transcripts = sorted(glob.glob(os.path.join(BASE_DIR, "dataset_yolo_transcripts", "images", "test", "*.*")))
            portal_sample = os.path.join(BASE_DIR, "sample", "NguyenBachTung_Academic_Transcript.jpg")
            syn_files = clean_forms + clean_transcripts
            if os.path.exists(portal_sample):
                syn_files.append(portal_sample)
            if not syn_files:
                test_syn_dir = os.path.join(BASE_DIR, "sample")
                syn_files = sorted(glob.glob(os.path.join(test_syn_dir, "*.jpg")) + glob.glob(os.path.join(test_syn_dir, "*.png")))

            if syn_files:
                chosen_group = st.selectbox("Lọc theo nhóm biểu mẫu:", list(GROUP_FILTERS.keys()), index=0)
                filtered_files = [f for f in syn_files if _match_group(f, GROUP_FILTERS[chosen_group])]
                sample_map = {}
                for f in filtered_files:
                    bn = os.path.basename(f)
                    tid = all_tmap.get(os.path.splitext(bn)[0], "")
                    lbl = f"{bn} ({tid})" if tid else bn
                    sample_map[lbl] = f
                if sample_map:
                    chosen_sample_name = st.selectbox(
                        f"Chọn bản scan sạch ({len(sample_map)} mẫu):",
                        list(sample_map.keys()),
                        index=0,
                    )
                    sample_image_path = sample_map[chosen_sample_name]
                else:
                    st.warning("Không có mẫu nào khớp nhóm đã chọn.")
            else:
                st.warning("Chưa tìm thấy tập ảnh test scan sạch. Bạn có thể chuyển sang chế độ 'Tải ảnh từ máy tính (Upload)'.")
        else:
            test_camera_dir = os.path.join(BASE_DIR, "dataset_yolo_domain_adaptation", "images", "test")
            camera_files = sorted(glob.glob(os.path.join(test_camera_dir, "*.jpg")))
            if not camera_files:
                # Fallback sang thư mục sample cục bộ đi kèm mã nguồn
                test_camera_dir = os.path.join(BASE_DIR, "sample")
                camera_files = sorted(glob.glob(os.path.join(test_camera_dir, "REAL_*.jpg")))
            if camera_files:
                sample_map = {os.path.basename(f): f for f in camera_files}
                chosen_sample_name = st.selectbox(
                    f"Chọn ảnh chụp smartphone ({len(sample_map)} ảnh):",
                    list(sample_map.keys()),
                    index=0,
                )
                sample_image_path = sample_map[chosen_sample_name]
            else:
                st.warning("Chưa tìm thấy tập ảnh test camera. Bạn có thể chuyển sang chế độ 'Tải ảnh từ máy tính (Upload)'.")
    else:
        uploaded_image_file = st.file_uploader(
            "Tải lên ảnh tài liệu học vụ (PNG, JPG, JPEG):",
            type=["png", "jpg", "jpeg"]
        )

    st.markdown("---")
    st.markdown("### 🔬 Tiền Xử Lý Ảnh (CamScanner Offline)")
    enable_auto_scanner = st.toggle(
        "✨ Tự động Quét & Nắn phẳng (CamScanner Magic Color Offline)",
        value=False,
        help="Tự động tìm 4 góc tờ giấy A4 trên nền bàn (LAB + Canny), nắn phẳng phối cảnh, khử bóng đổ và tăng tương phản kiểu CamScanner Magic Color (chạy 100% offline bằng OpenCV)."
    )
    st.info("💡 **Gợi ý kiểm thử:** Hãy chọn các mẫu ảnh camera có góc nghiêng hoặc bóng đổ để quan sát năng lực thích nghi miền (Domain Adaptation) của YOLOv11.")

    st.markdown("---")
    st.markdown("### ⏱️ Đo kiểm HITL Công bằng (Ghi Log Thô)")
    enable_hitl_logger = st.toggle(
        "📝 Bật Chế độ Ghi Log Bấm giờ HITL",
        value=False,
        help="Tự động ghi nhận đủ 5 công đoạn (tải ảnh, AI suy luận, rà soát mắt, sửa ô, xác nhận) vào hitl_raw_timing_logs.csv."
    )
    hitl_participant_id = "P01_Tester1"
    hitl_session_order = "Session_1"
    hitl_upload_sec = 3.0
    if enable_hitl_logger:
        hitl_participant_id = st.selectbox(
            "Người tham gia (Participant ID):",
            ["P01_Tester1", "P02_Tester2", "P03_Tester3", "P04_Tester4"],
            index=0,
        )
        hitl_session_order = st.selectbox(
            "Phiên đối chứng chéo:",
            ["Session_1", "Session_2"],
            index=0,
        )
        hitl_upload_sec = st.number_input(
            "Thời gian chọn/tải ảnh (giây):",
            min_value=0.5,
            max_value=60.0,
            value=3.0,
            step=0.5,
        )


# =====================================================================
# 4. TIẾN TRÌNH XỬ LÝ SUY LUẬN (INFERENCE EXECUTION)
# =====================================================================

# Xác định ảnh đầu vào
target_image_pil = None
target_file_label = ""

if input_mode == "Chọn mẫu kiểm thử thực tế có sẵn" and sample_image_path and os.path.exists(sample_image_path):
    from PIL import ImageOps as _ImageOps
    target_image_pil = _ImageOps.exif_transpose(Image.open(sample_image_path)).convert("RGB")
    target_file_label = os.path.basename(sample_image_path)
elif input_mode == "Tải ảnh từ máy tính (Upload)" and uploaded_image_file is not None:
    from PIL import ImageOps as _ImageOps
    target_image_pil = _ImageOps.exif_transpose(Image.open(uploaded_image_file)).convert("RGB")
    target_file_label = uploaded_image_file.name

if target_image_pil is None:
    st.warning("👉 Vui lòng chọn một mẫu tài liệu có sẵn từ thanh bên trái hoặc tải lên ảnh tài liệu của bạn để bắt đầu phân tích.")
    st.stop()

# Tải mô hình
with st.spinner("⏳ Đang khởi tạo mô hình YOLOv11 Layout và VietOCR fine-tuned..."):
    engine = get_inference_engine(chosen_yolo_path, conf_thresh, device_choice)

# Tiền xử lý Virtual Document Scanner nếu được kích hoạt
effective_image_pil = target_image_pil
scan_meta = None
if enable_auto_scanner:
    from pipeline.core.document_scanner import default_scanner
    effective_image_pil, scan_meta = default_scanner.scan(target_image_pil)
else:
    # Nhắc tự động nếu phát hiện ảnh chụp điện thoại / có nền bàn tối xung quanh mà chưa bật CamScanner Offline
    _arr_chk = np.array(target_image_pil)
    _border_mean = float(np.mean(np.concatenate([
        _arr_chk[:15, :, :].reshape(-1, 3),
        _arr_chk[-15:, :, :].reshape(-1, 3),
        _arr_chk[:, :15, :].reshape(-1, 3),
        _arr_chk[:, -15:, :].reshape(-1, 3),
    ])))
    _looks_camera = any(k in target_file_label.lower() for k in ("img_", "real", "photo", "cam")) or (_border_mean < 195.0)
    if _looks_camera:
        st.warning(
            "📸 **Phát hiện ảnh chụp camera / có nền viền bàn:** Công tắc **✨ Tự động Quét & Nắn phẳng (CamScanner Magic Color Offline)** "
            "ở thanh bên trái đang **TẮT**. Hãy bật công tắc này để cắt nền bàn, nắn phẳng phối cảnh và tránh đọc sót MSSV / chữ ký!"
        )

# Nút thực hiện nhận dạng & thẩm định
engine_badge = "⚡ `ONNX Runtime (.onnx)`" if chosen_yolo_path.endswith(".onnx") else "🔥 `PyTorch Native (.pt)`"
st.markdown(f"### 📄 Tài liệu: `{target_file_label}` &nbsp;|&nbsp; Engine: {engine_badge} &nbsp;|&nbsp; Thiết bị: `{device_choice}`" + (" *(✨ Đã bật Auto Doc Scanner)*" if enable_auto_scanner else ""))
process_col1, process_col2 = st.columns([1, 4])
with process_col1:
    btn_run = st.button("🚀 BẮT ĐẦU PHÂN TÍCH & THẨM ĐỊNH", type="primary", use_container_width=True)

# Session state lưu kết quả phân tích
proc_key = f"{target_file_label}_scanner_{enable_auto_scanner}_engine_{os.path.basename(chosen_yolo_path)}_{device_choice}_{conf_thresh}"
if "last_processed_file" not in st.session_state or st.session_state["last_processed_file"] != proc_key or btn_run:
    with st.spinner(f"🔍 Đang chạy suy luận qua {engine_badge}, trích xuất chữ VietOCR và thẩm định quy chế..."):
        t_start = time.perf_counter()
        res = engine.process_document(effective_image_pil, form_type=selected_form_code, validate=True)
        t_elapsed = round((time.perf_counter() - t_start) * 1000, 1)
        res["document_file"] = target_file_label
        res["pipeline_latency_ms"] = t_elapsed
        st.session_state["inference_result"] = res
        st.session_state["last_processed_file"] = proc_key
        st.session_state["hitl_t_ai_done"] = time.perf_counter()
        st.session_state["hitl_t_edit_start"] = None
        st.session_state["hitl_t_edit_done"] = None
        st.session_state["num_changed_fields"] = 0
        st.session_state["manual_edited"] = False

result = st.session_state.get("inference_result")

if not result:
    st.stop()

# Lấy các thành phần kết quả
validation = result.get("validation", {})
entities = result.get("entities", {})
courses = result.get("courses_table", [])
raw_detections = result.get("raw_detections", [])
verification = result.get("verification", {})
status = validation.get("status", "WARNING")
form_type = validation.get("form_type", "UNKNOWN")
form_name = validation.get("form_type_name", validation.get("form_name", "Không xác định"))
compliance_score = validation.get("compliance_score", 0.0)
summary = validation.get("summary", {})


# =====================================================================
# 5. KHỐI THẺ TỔNG QUAN (METRIC HEADERS)
# =====================================================================
st.markdown("---")
m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)

with m_col1:
    status_html = ""
    if status == "VALID":
        status_html = '<span class="status-valid">🟢 HỢP LỆ (VALID)</span>'
    elif status == "WARNING":
        status_html = '<span class="status-warning">🟡 CẢNH BÁO (WARNING)</span>'
    else:
        status_html = '<span class="status-invalid">🔴 VI PHẠM (INVALID)</span>'
    st.markdown(f'<div class="metric-card"><div class="title">Trạng thái Hồ sơ</div><div>{status_html}</div></div>', unsafe_allow_html=True)

with m_col2:
    st.markdown(f'<div class="metric-card"><div class="title">Điểm Tuân thủ Quy chế</div><div class="value" style="color: {"#1E7E34" if compliance_score>=75 else "#C53030"};">{compliance_score}%</div></div>', unsafe_allow_html=True)

with m_col3:
    st.markdown(f'<div class="metric-card"><div class="title">Vùng Layout phát hiện</div><div class="value">{len(raw_detections)}</div></div>', unsafe_allow_html=True)

with m_col4:
    sig_count = verification.get("signature_count", 0)
    stamp_count = verification.get("stamp_count", 0)
    st.markdown(f'<div class="metric-card"><div class="title">Chữ ký & Mộc đỏ</div><div class="value">{sig_count} ký | {stamp_count} mộc</div></div>', unsafe_allow_html=True)

with m_col5:
    st.markdown(f'<div class="metric-card"><div class="title">Dòng Bảng điểm trích xuất</div><div class="value">{len(courses)} dòng</div></div>', unsafe_allow_html=True)


# =====================================================================
# 6. GIAO DIỆN 4 TABS CHI TIẾT
# =====================================================================
latency_val = result.get("pipeline_latency_ms")
latency_str = f"{latency_val} ms" if latency_val else "N/A"
st.caption(f"⏱️ **Thời gian xử lý toàn trình (End-to-End):** `{latency_str}` &nbsp;|&nbsp; **Động cơ Bố cục:** {engine_badge} (`{os.path.basename(chosen_yolo_path)}`) &nbsp;|&nbsp; **Động cơ OCR:** `VietOCR (vgg_transformer)`")
st.markdown("<br>", unsafe_allow_html=True)
tab1, tab2, tab3, tab4 = st.tabs([
    "👁️ Trực quan hóa Layout (YOLOv11)",
    "📋 Dữ liệu Cấu trúc & OCR (VietOCR)",
    "⚖️ Thẩm định Quy chế (Academic Rule Engine)",
    "🔬 Benchmark Nghiên cứu (RQ1 & RQ2 Hub)"
])


# ---------------------------------------------------------------------
# TAB 1: TRỰC QUAN HÓA LAYOUT (YOLOV11)
# ---------------------------------------------------------------------
with tab1:
    st.subheader("🖼️ Trực quan hóa Phân tích Bố cục Tài liệu")
    
    t1_c1, t1_c2, t1_c3 = st.columns([1, 1, 2])
    with t1_c1:
        toggle_labels = st.checkbox("Hiển thị nhãn lớp & điểm tin cậy", value=True)
    with t1_c2:
        toggle_banner = st.checkbox("Hiển thị thanh trạng thái thẩm định", value=True)
    with t1_c3:
        st.caption(f"Loại biểu mẫu nhận diện: **{form_name} ({form_type})** | Nguồn: {validation.get('form_type_source', 'N/A')}")

    if enable_auto_scanner:
        st.info("🪄 **Đã áp dụng Tiền xử lý Auto Document Scanner:** Ảnh đã được nắn phẳng phối cảnh và khử bóng đổ không đều trước khi đưa vào mô hình AI.", icon="✨")
        with st.expander("👁️ So sánh: Ảnh gốc Camera vs Ảnh đã Quét phẳng (Virtual Scan)"):
            c_s1, c_s2 = st.columns(2)
            with c_s1:
                st.markdown("**Ảnh chụp Camera gốc:**")
                st.image(target_image_pil, use_container_width=True)
            with c_s2:
                st.markdown("**Ảnh sau khi Quét & Khử bóng (Virtual Scan):**")
                st.image(effective_image_pil, use_container_width=True)

    # Tạo ảnh trực quan hóa (có cache để giao diện phản hồi tức thì, không bị trễ)
    vis_cache_key = f"{target_file_label}_{enable_auto_scanner}_{toggle_labels}_{toggle_banner}_{status}_{compliance_score}_{len(raw_detections)}"
    if st.session_state.get("vis_cache_key") != vis_cache_key or "cached_annotated_img" not in st.session_state:
        st.session_state["cached_annotated_img"] = engine.create_visualization(effective_image_pil, result, show_labels=toggle_labels, show_banner=toggle_banner)
        st.session_state["vis_cache_key"] = vis_cache_key
    annotated_img = st.session_state["cached_annotated_img"]

    col_view1, col_view2 = st.columns(2)
    with col_view1:
        st.markdown("**Ảnh tài liệu đầu vào (Input Document):**" if not enable_auto_scanner else "**Ảnh sau tiền xử lý (Scanned Document):**")
        st.image(effective_image_pil, use_container_width=True)
    with col_view2:
        st.markdown("**Ảnh dự đoán phân vùng Bố cục (YOLOv11 Layout Detections):**")
        st.image(annotated_img, use_container_width=True)

    # Chi tiết các Bounding Boxes
    with st.expander(f"🔍 Danh sách chi tiết {len(raw_detections)} vùng Bounding Box phát hiện được:"):
        det_data = []
        for idx, d in enumerate(raw_detections, 1):
            det_data.append({
                "STT": idx,
                "Lớp đối tượng": d.get("class_name"),
                "Tọa độ [x0, y0, x1, y1]": str(d.get("box")),
                "Độ tin cậy YOLO": f"{d.get('confidence', 0.0):.3f}",
                "Văn bản trích xuất (VietOCR)": d.get("text", "")
            })
        st.dataframe(pd.DataFrame(det_data), use_container_width=True)


# ---------------------------------------------------------------------
# TAB 2: DỮ LIỆU CẤU TRÚC & OCR (VIETOCR)
# ---------------------------------------------------------------------
with tab2:
    t2_head_c1, t2_head_c2 = st.columns([3, 1])
    with t2_head_c1:
        st.subheader("📋 Kết quả Trích xuất Dữ liệu Cấu trúc & OCR Tiếng Việt")
    with t2_head_c2:
        is_editing = st.toggle(
            "✏️ Chế độ Chỉnh sửa thủ công (HITL)",
            value=st.session_state.get("is_editing_tab2", False),
            help="Bật chế độ này để Thêm, Sửa hoặc Xóa thông tin định danh và dòng môn học khi AI nhận diện có sai sót."
        )
        st.session_state["is_editing_tab2"] = is_editing

    if st.session_state.get("manual_edited"):
        st.success("✍️ **Dữ liệu đã được hiệu chỉnh thủ công (Human-in-the-Loop)**. Báo cáo thẩm định quy chế và điểm tuân thủ đã được tính toán lại theo dữ liệu mới nhất.", icon="✅")

    cur_form_type = validation.get("form_type", "")
    field_labels = {
        "student_name": "Họ và tên sinh viên",
        "student_id": "Mã số sinh viên (MSSV)",
        "class_name": "Lớp sinh hoạt",
        "faculty": "Khoa đào tạo",
        "major": "Chuyên ngành",
        "dob": "Ngày tháng năm sinh",
        "pob": "Nơi cấp chứng chỉ" if cur_form_type == "T07_CHUYEN_DIEM_NN" else "Nơi sinh",
        "phone": "Số điện thoại liên hệ",
        "email": "Email sinh viên / trường",
        "date": "Ngày lập đơn",
        "reason": "Lý do làm đơn",
        "degree_info": "Bậc đào tạo / Khóa học"
    }

    if not is_editing:
        # ==========================================
        # CHẾ ĐỘ XEM CHUẨN (VIEW MODE)
        # ==========================================
        col_e1, col_e2 = st.columns([1, 1])

        with col_e1:
            # Thông tin Cơ sở Đào tạo (Theo định hướng GVHD: Lưu nguyên văn Raw + Chuẩn hóa Canonical)
            school_info = validation.get("normalized", {}).get("school_info") or {}
            raw_school = school_info.get("raw_name") or entities.get("school_name", "TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT TP. HỒ CHÍ MINH")
            canon_school = school_info.get("canonical_name", SCHOOL_NAME)
            is_hist = school_info.get("is_historical", True)

            st.markdown(f"""
            <div style="background-color: #F8FAFC; border-left: 4px solid #1B365D; padding: 12px 16px; border-radius: 0 8px 8px 0; margin-bottom: 16px; border: 1px solid #E2E8F0; border-left-width: 4px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                    <span style="font-size: 11px; color: #4A5568; font-weight: 700; text-transform: uppercase;">🏛️ Cơ sở Đào tạo (School Name)</span>
                    <span style="background-color: {'#EBF8FF' if is_hist else '#E6F7E9'}; color: {'#2B6CB0' if is_hist else '#22543D'}; font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 12px; border: 1px solid {'#BEE3F8' if is_hist else '#C6F6D5'};">{'📜 Tên gọi lịch sử hợp lệ' if is_hist else '✅ Tên gọi chính thức hiện hành'}</span>
                </div>
                <div style="font-size: 13px; line-height: 1.5;">
                    <span style="color: #718096; font-size: 12px;">Nguyên văn văn bản (Raw):</span><br>
                    <strong style="color: #2D3748; font-size: 13px;">{raw_school}</strong><br>
                    <span style="color: #718096; font-size: 12px; margin-top: 4px; display: inline-block;">Chuẩn hóa quản lý (Canonical):</span><br>
                    <strong style="color: #1B365D; font-size: 14px;">{canon_school}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("#### 👤 Thông tin Định danh Sinh viên (Identity Fields)")
            has_any_entity = False
            for k, label in field_labels.items():
                if k in entities:
                    has_any_entity = True
                    val = entities[k]
                    val_str = ", ".join(str(v) for v in val) if isinstance(val, list) else str(val)
                    st.markdown(f"""
                    <div class="entity-box">
                        <span style="font-size: 12px; color: #6C7A89; font-weight: 600;">{label}</span><br>
                        <strong style="font-size: 15px; color: #1B365D;">{val_str}</strong>
                    </div>
                    """, unsafe_allow_html=True)

            if not has_any_entity:
                st.info("Chưa phát hiện trường định danh rõ ràng từ ảnh này.")

        with col_e2:
            st.markdown("#### 🔏 Phát hiện Dấu hiệu Chữ ký & Mộc đỏ (Presence Detection)")
            st.markdown(f"""
            - **Dấu hiệu mộc đỏ (Stamp Presence):** {"✅ Đã phát hiện dấu hiệu (" + str(verification.get("stamp_count", 0)) + " vùng)" if verification.get("has_stamp") else "❌ Không phát hiện dấu hiệu mộc đỏ"}
            - **Dấu hiệu chữ ký (Signature Presence):** {"✅ Đã phát hiện dấu hiệu nét mực (" + str(verification.get("signature_count", 0)) + " vùng)" if verification.get("has_signature") else "❌ Không phát hiện dấu hiệu chữ ký"}
            - **Ghi chú phạm vi:** *Chỉ phát hiện có/không có dấu hiệu nét mực thị giác, chưa định danh người ký.*
            - **Yêu cầu loại mẫu:** {validation.get("form_spec", {}).get("signers", "Theo quy chế chung")}
            """)

            st.markdown("#### 💾 Xuất Dữ liệu Cấu trúc")
            json_str = json.dumps(result, ensure_ascii=False, indent=2, default=str)
            st.download_button(
                label="📥 Tải xuống Dữ liệu JSON (Full Extraction)",
                data=json_str,
                file_name=f"{os.path.splitext(target_file_label)[0]}_extracted.json",
                mime="application/json",
                use_container_width=True
            )

        # Bảng điểm học phần
        st.markdown("---")
        st.markdown("#### 📊 Bảng Điểm & Học Phần Trích Xuất (Gom Cụm Dòng Trục Y)")
        if courses:
            def _format_code_source(src_val):
                s = str(src_val or "").upper()
                if s == "KB_INFERRED":
                    return "⚠️ [Suy luận từ KB — cần xác nhận mã trên giấy]"
                if s == "HITL_VERIFIED":
                    return "✅ Đã xác nhận bởi cán bộ (HITL)"
                return "✅ Đọc trực tiếp (OCR)"

            kb_inferred_rows = [
                c.get("course_code", "")
                for c in courses
                if str(c.get("course_code_source", "")).upper() == "KB_INFERRED"
            ]
            if kb_inferred_rows:
                st.warning(
                    f"⚠️ **Cảnh báo nguồn mã học phần (`[R4D]` — {len(kb_inferred_rows)} dòng):** "
                    f"Cột Mã MH không có bbox OCR trực tiếp nên hệ thống suy luận tạm từ Tên học phần qua Knowledge Base "
                    f"(`{', '.join(kb_inferred_rows)}`). Vui lòng đối chiếu ảnh gốc và bấm **✏️ Chỉnh sửa / Xác nhận (HITL)** để xác nhận mã trên giấy!"
                )

            course_display_list = []
            for idx, c in enumerate(courses, 1):
                course_display_list.append({
                    "STT": idx,
                    "Mã học phần": c.get("course_code", "N/A"),
                    "Nguồn mã học phần": _format_code_source(c.get("course_code_source")),
                    "Tên học phần": c.get("course_name", "N/A"),
                    "Số tín chỉ": c.get("credits", "N/A"),
                    "Điểm trích xuất (Hệ 10 | 4 | Chữ)": c.get("score", "N/A"),
                    "Độ tin cậy OCR min": f"{c.get('min_ocr_confidence', 0.0):.3f}" if c.get("min_ocr_confidence") else "N/A"
                })
            df_courses = pd.DataFrame(course_display_list)
            st.dataframe(df_courses, use_container_width=True)

            csv_courses = df_courses.to_csv(index=False, encoding="utf-8-sig")
            st.download_button(
                label="📥 Tải Bảng Điểm CSV",
                data=csv_courses,
                file_name=f"{os.path.splitext(target_file_label)[0]}_courses.csv",
                mime="text/csv"
            )
        else:
            st.info("ℹ️ Biểu mẫu này không chứa bảng điểm học phần hoặc không nhận diện được dòng học phần.")

    else:
        # ==========================================
        # CHẾ ĐỘ CHỈNH SỬA THỦ CÔNG (EDIT / CRUD MODE)
        # ==========================================
        if st.session_state.get("hitl_t_edit_start") is None:
            st.session_state["hitl_t_edit_start"] = time.perf_counter()
        st.markdown("---")
        st.markdown("### 🛠️ Giao diện Hiệu chỉnh Thủ công (Human-in-the-Loop Editor)")
        st.caption("Cho phép Thêm / Sửa / Xóa bất kỳ thông tin nào bị OCR nhận diện nhầm, sau đó hệ thống sẽ tự động thẩm định lại theo quy chế.")

        # KPI Card: Phân tách rõ chỉ số tham chiếu thực nghiệm 90 lượt vs số đo trực tiếp của hồ sơ đang mở
        st.caption("📊 *3 thẻ có nhãn **(Benchmark 90 lượt)** là chỉ số tổng hợp cố định từ thực nghiệm HITL (N=3), chỉ thẻ **Số ô đã hiệu chỉnh** đo trực tiếp trên hồ sơ đang mở.*")
        h_m1, h_m2, h_m3, h_m4 = st.columns(4)
        with h_m1:
            st.metric("🧑‍💻 Thao tác người (Benchmark 90 lượt)", "35.75 giây", help="Số liệu tham chiếu thực nghiệm 90 lượt (N=3): Review 29.0s + Edit 8.1s + Confirm 2.1s (TB 39.2s) | Tổng gồm chờ AI đồng bộ: TV 91.52s")
        with h_m2:
            st.metric("🎯 Ô đúng sẵn (Benchmark 90 lượt)", "98.21%", help="Số liệu tham chiếu thực nghiệm 90 lượt: 1.368/1.393 ô không cần sửa (TB 0.56 ô/hồ sơ) | Hồ sơ Zero-edit: 68.89% (31/45)")
        with h_m3:
            st.metric("✍️ Số ô đã sửa (Hồ sơ đang mở)", f"{st.session_state.get('num_changed_fields', 0)} ô", help="Đếm trực tiếp số ô bạn vừa thay đổi so với đầu ra AI gốc của hồ sơ hiện tại")
        with h_m4:
            st.metric("⚡ Giảm công sức (Benchmark 90 lượt)", "-66.11%", help="Số liệu tham chiếu thực nghiệm 90 lượt so với nhập tay MANUAL 105.50s trung vị (TB -61.91%) | Chặn 3/3 vi phạm (0% FAR)")

        st.markdown("<br>", unsafe_allow_html=True)

        with st.form("hitl_edit_form"):
            st.markdown("#### 1️⃣ Chỉnh sửa Thông tin Định danh (Identity Fields)")
            
            # Chia làm 2 cột input
            e_col1, e_col2 = st.columns(2)
            edited_entities = {}
            
            # Cột 1: Thông tin cơ bản
            with e_col1:
                cur_name = entities.get("student_name", "")
                if isinstance(cur_name, list): cur_name = ", ".join(cur_name)
                edited_entities["student_name"] = st.text_input("👤 Họ và tên sinh viên:", value=str(cur_name))

                cur_id = entities.get("student_id", "")
                if isinstance(cur_id, list): cur_id = ", ".join(cur_id)
                edited_entities["student_id"] = st.text_input("🆔 Mã số sinh viên (MSSV):", value=str(cur_id))

                cur_class = entities.get("class_name", "")
                if isinstance(cur_class, list): cur_class = ", ".join(cur_class)
                edited_entities["class_name"] = st.text_input("🏫 Lớp sinh hoạt:", value=str(cur_class))

                cur_fac = entities.get("faculty", "")
                if isinstance(cur_fac, list): cur_fac = ", ".join(cur_fac)
                edited_entities["faculty"] = st.text_input("🏢 Khoa đào tạo:", value=str(cur_fac))

            # Cột 2: Thông tin liên hệ & Đơn
            with e_col2:
                cur_phone = entities.get("phone", "")
                if isinstance(cur_phone, list): cur_phone = ", ".join(cur_phone)
                edited_entities["phone"] = st.text_input("📞 Số điện thoại liên hệ:", value=str(cur_phone))

                cur_date = entities.get("date", "")
                if isinstance(cur_date, list): cur_date = ", ".join(cur_date)
                edited_entities["date"] = st.text_input("📅 Ngày lập đơn (dd/mm/yyyy):", value=str(cur_date))

                cur_major = entities.get("major", "")
                if isinstance(cur_major, list): cur_major = ", ".join(cur_major)
                edited_entities["major"] = st.text_input("🎓 Chuyên ngành:", value=str(cur_major))

                cur_reason = entities.get("reason", "")
                if isinstance(cur_reason, list): cur_reason = ", ".join(cur_reason)
                edited_entities["reason"] = st.text_input("📝 Lý do làm đơn:", value=str(cur_reason))

            st.markdown("#### 2️⃣ Kiểm tra Dấu hiệu Chữ ký & Con dấu (Presence Detection)")
            p_col1, p_col2 = st.columns(2)
            with p_col1:
                has_stamp_check = st.checkbox("Phát hiện dấu hiệu con dấu mộc đỏ (Stamp Presence)", value=verification.get("has_stamp", False))
                stamp_num = st.number_input("Số vùng dấu hiệu mộc đỏ:", min_value=0, max_value=10, value=int(verification.get("stamp_count", 0)))
            with p_col2:
                has_sig_check = st.checkbox("Phát hiện dấu hiệu nét mực chữ ký (Signature Presence)", value=verification.get("has_signature", False))
                sig_num = st.number_input("Số vùng dấu hiệu chữ ký:", min_value=0, max_value=20, value=int(verification.get("signature_count", 0)))

            st.markdown("#### 3️⃣ Chỉnh sửa Bảng Điểm & Học Phần (Thêm / Sửa / Xóa dòng)")
            st.caption("💡 **Mẹo:** Bạn có thể click trực tiếp vào ô để **Sửa**, click vào dòng cuối có dấu `+` để **Thêm dòng môn học**, hoặc chọn dòng và nhấn phím **Delete** trên bàn phím để **Xóa dòng**.")

            # Chuẩn bị DataFrame cho data_editor (giữ rõ nguồn gốc mã học phần để cán bộ đối chiếu)
            table_rows_data = []
            for c in courses:
                _src = str(c.get("course_code_source", "")).upper()
                _src_lbl = (
                    "⚠️ Suy luận từ KB — cần xác nhận mã trên giấy" if _src == "KB_INFERRED"
                    else ("✅ Đã xác nhận (HITL)" if _src == "HITL_VERIFIED" else "✅ Đọc trực tiếp (OCR)")
                )
                table_rows_data.append({
                    "Mã học phần": str(c.get("course_code", "")),
                    "Nguồn mã (Trước xác nhận)": _src_lbl,
                    "Tên học phần": str(c.get("course_name", "")),
                    "Số tín chỉ": str(c.get("credits", "")),
                    "Điểm (Hệ 10)": str(c.get("score", ""))
                })
            if not table_rows_data:
                table_rows_data.append({"Mã học phần": "", "Nguồn mã (Trước xác nhận)": "Nhập thủ công", "Tên học phần": "", "Số tín chỉ": "", "Điểm (Hệ 10)": ""})

            df_edit_courses = pd.DataFrame(table_rows_data)
            edited_courses_df = st.data_editor(
                df_edit_courses,
                num_rows="dynamic",
                use_container_width=True,
                disabled=["Nguồn mã (Trước xác nhận)"],
                column_config={
                    "Mã học phần": st.column_config.TextColumn(help="VD: MOBI330980, MATH141701", required=True),
                    "Nguồn mã (Trước xác nhận)": st.column_config.TextColumn(help="Cho biết mã đọc trực tiếp từ OCR hay suy luận từ Knowledge Base"),
                    "Tên học phần": st.column_config.TextColumn(help="Tên đầy đủ của môn học", required=True),
                    "Số tín chỉ": st.column_config.TextColumn(help="Số tín chỉ (VD: 3, 4)"),
                    "Điểm (Hệ 10)": st.column_config.TextColumn(help="VD: 8.6, 6.4, 0.0", required=True),
                },
                key="hitl_data_editor"
            )

            # Nút Lưu thay đổi bên trong form
            st.markdown("---")
            btn_save = st.form_submit_button("💾 Lưu thay đổi & Thẩm định lại Quy chế", type="primary", use_container_width=True)

        # Nút khôi phục ngoài form
        r_col1, r_col2 = st.columns([1, 1])
        with r_col1:
            if st.button("🔄 Khôi phục kết quả AI gốc (Reset to AI)", use_container_width=True):
                if "manual_edited" in st.session_state:
                    del st.session_state["manual_edited"]
                if "last_processed_file" in st.session_state:
                    del st.session_state["last_processed_file"]
                st.session_state["is_editing_tab2"] = False
                st.toast("🔄 Đã khôi phục kết quả nhận dạng AI gốc!", icon="🔄")
                st.rerun()

        # Xử lý khi nhấn Lưu
        if btn_save:
            # Đo lường CHÍNH XÁC số ô người dùng thực tế đã thay đổi (gồm cả 0 cho Zero-edit)
            num_changed = 0
            for k, val in edited_entities.items():
                orig_val = str(entities.get(k, "")).strip()
                if str(val).strip() != orig_val:
                    num_changed += 1
            if bool(has_stamp_check) != bool(verification.get("has_stamp", False)):
                num_changed += 1
            if bool(has_sig_check) != bool(verification.get("has_signature", False)):
                num_changed += 1
            if len(edited_courses_df) != len(courses):
                num_changed += abs(len(edited_courses_df) - len(courses))
            st.session_state["num_changed_fields"] = num_changed
            st.session_state["hitl_t_edit_done"] = time.perf_counter()

            # 1. Cập nhật Entities (giữ lại các trường phụ không hiển thị trên form sửa như school_name, dob, pob, email, degree_info)
            clean_ents = {k: v for k, v in entities.items() if k not in edited_entities}
            for k, val in edited_entities.items():
                v_str = str(val).strip()
                if v_str:
                    clean_ents[k] = v_str
            st.session_state["inference_result"]["entities"] = clean_ents

            # 2. Cập nhật Verification
            st.session_state["inference_result"]["verification"]["has_stamp"] = has_stamp_check
            st.session_state["inference_result"]["verification"]["stamp_count"] = int(stamp_num)
            st.session_state["inference_result"]["verification"]["has_signature"] = has_sig_check
            st.session_state["inference_result"]["verification"]["signature_count"] = int(sig_num)

            # 3. Cập nhật Bảng điểm
            def _clean_cell(val):
                if val is None or pd.isna(val):
                    return ""
                txt = str(val).strip()
                return "" if txt.lower() in ("none", "nan") else txt

            new_courses_list = []
            for _, r in edited_courses_df.iterrows():
                c_code = _clean_cell(r.get("Mã học phần", ""))
                c_name = _clean_cell(r.get("Tên học phần", ""))
                c_cred = _clean_cell(r.get("Số tín chỉ", ""))
                c_score = _clean_cell(r.get("Điểm (Hệ 10)", ""))
                if c_code or c_name:
                    new_courses_list.append({
                        "course_code": c_code,
                        "course_code_source": "HITL_VERIFIED",
                        "course_name": c_name,
                        "credits": c_cred,
                        "score": c_score,
                        "scores": [c_score] if c_score else [],
                        "row_box": [0, 0, 0, 0]
                    })
            st.session_state["inference_result"]["courses_table"] = new_courses_list

            # 4. Chạy lại Rule Engine Thẩm định
            re_val = engine.rule_engine.validate(st.session_state["inference_result"], form_type=form_type)
            st.session_state["inference_result"]["validation"] = re_val
            st.session_state["manual_edited"] = True

            st.toast("✅ Đã lưu dữ liệu hiệu chỉnh và cập nhật lại báo cáo thẩm định!", icon="🎉")
            st.rerun()

    # Khối Xác nhận & Ghi Log Thô HITL (khi bật Chế độ Đo kiểm HITL ở Sidebar)
    if enable_hitl_logger:
        st.markdown("---")
        st.markdown("### ⏱️ Xác nhận Hoàn tất & Ghi Log Thô Đo kiểm HITL")
        import re as _re_hitl
        from datetime import datetime as _dt_hitl
        _doc_m = _re_hitl.search(r"(FTEST_\d{3}|REAL_\d{3}_IMG_\d+|PRINT_\d{3})", target_file_label, flags=_re_hitl.IGNORECASE)
        _default_doc_id = _doc_m.group(1).upper() if _doc_m else os.path.splitext(target_file_label)[0]
        hitl_doc_id_input = st.text_input("Mã hồ sơ ghi log (Doc ID):", value=_default_doc_id, key="hitl_log_doc_id")

        if st.button("✅ Xác nhận Hồ sơ & Ghi Log Bấm giờ Thô (hitl_raw_timing_logs.csv)", type="primary", use_container_width=True):
            t_confirm_click = time.perf_counter()
            t_ai_done = st.session_state.get("hitl_t_ai_done") or t_confirm_click
            t_edit_start = st.session_state.get("hitl_t_edit_start")
            t_edit_done = st.session_state.get("hitl_t_edit_done")

            t_ai_infer_s = round((result.get("pipeline_latency_ms") or 0.0) / 1000.0, 3)
            if t_edit_start is not None and t_edit_start >= t_ai_done:
                t_review_s = round(max(0.1, t_edit_start - t_ai_done), 2)
                t_edit_end = t_edit_done if (t_edit_done and t_edit_done >= t_edit_start) else t_confirm_click
                t_edit_s = round(max(0.0, t_edit_end - t_edit_start), 2)
                t_confirm_s = round(max(0.2, t_confirm_click - t_edit_end), 2)
            else:
                t_review_s = round(max(0.5, t_confirm_click - t_ai_done), 2)
                t_edit_s = 0.0
                t_confirm_s = 1.0

            total_time_s = round(float(hitl_upload_sec) + t_ai_infer_s + t_review_s + t_edit_s + t_confirm_s, 2)
            fields_total = max(1, len(entities) + 2 + len(courses) * 4)
            fields_edited = int(st.session_state.get("num_changed_fields", 0))
            zero_edit_doc = (fields_edited == 0)

            out_dir_hitl = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2", "hitl_confirmed_outputs")
            os.makedirs(out_dir_hitl, exist_ok=True)
            ts_str = _dt_hitl.now().strftime("%Y%m%d_%H%M%S")
            json_out_path = os.path.join(out_dir_hitl, f"{hitl_participant_id}_{hitl_doc_id_input}_{ts_str}.json")
            with open(json_out_path, "w", encoding="utf-8") as fj:
                json.dump(st.session_state["inference_result"], fj, ensure_ascii=False, indent=2, default=str)

            raw_log_path = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2", "hitl_raw_timing_logs.csv")
            new_log_row = pd.DataFrame([{
                "trial_id": f"TRIAL_{ts_str}",
                "participant_id": hitl_participant_id,
                "session_order": hitl_session_order,
                "doc_id": hitl_doc_id_input,
                "form_type": form_type,
                "mode": "AI_HITL",
                "t_upload_s": round(float(hitl_upload_sec), 2),
                "t_ai_infer_s": t_ai_infer_s,
                "t_review_s": t_review_s,
                "t_edit_s": t_edit_s,
                "t_confirm_s": t_confirm_s,
                "total_time_s": total_time_s,
                "fields_total": fields_total,
                "fields_edited": fields_edited,
                "zero_edit_doc": zero_edit_doc,
                "confirmed_status": status,
                "confirmed_json_path": json_out_path,
                "timestamp": _dt_hitl.now().isoformat(timespec="seconds"),
            }])
            if os.path.exists(raw_log_path) and os.path.getsize(raw_log_path) > 0:
                new_log_row.to_csv(raw_log_path, mode="a", header=False, index=False, encoding="utf-8-sig")
            else:
                new_log_row.to_csv(raw_log_path, index=False, encoding="utf-8-sig")
            st.success(
                f"✅ Đã ghi log thô cho **{hitl_participant_id}** trên `{hitl_doc_id_input}` | "
                f"Tổng: **{total_time_s}s** (Tải {hitl_upload_sec}s + AI {t_ai_infer_s}s + Rà soát {t_review_s}s + Sửa {t_edit_s}s + Xác nhận {t_confirm_s}s) | "
                f"Đã sửa: `{fields_edited}` ô."
            )


# ---------------------------------------------------------------------
# TAB 3: BÁO CÁO THẨM ĐỊNH QUY CHẾ (RULE ENGINE)
# ---------------------------------------------------------------------
with tab3:
    st.subheader("⚖️ Báo cáo Thẩm định Quy chế Nghiệp vụ Học vụ")

    # Cơ chế Chuyển kiểm tra thủ công (Manual Review Escalation) theo chỉ đạo GVHD
    needs_manual = validation.get("needs_manual_review", False)
    is_auto = validation.get("is_acceptable_automatically", False)
    categories = validation.get("review_categories", ["NONE"])

    if is_auto:
        st.success("✅ **HỒ SƠ HỢP LỆ THEO QUY CHẾ — ĐỀ XUẤT TIẾP NHẬN** (Không phát hiện vi phạm quy chế hoặc khuyết thiếu trường bắt buộc; chờ cán bộ đối chiếu và xác nhận cuối cùng)")
    elif needs_manual:
        st.warning(f"🛡️ **CƠ CHẾ HITL: HỒ SƠ CẦN CHUYỂN SANG KIỂM TRA THỦ CÔNG** | Nhóm vi phạm / Nghi vấn: `{' | '.join(categories)}`")
        reasons = validation.get("manual_review_reasons", [])
        if reasons:
            with st.expander("📌 Xem danh sách chi tiết lý do kích hoạt kiểm tra thủ công:", expanded=True):
                for reason in reasons:
                    st.write(f"- {reason}")

    st.markdown(f"**Kết luận thẩm định:** {validation.get('status_text', validation.get('verdict_message', 'N/A'))}")
    st.progress(float(compliance_score) / 100.0)

    # Thống kê tổng hợp số luật
    rule_stat_col1, rule_stat_col2, rule_stat_col3, rule_stat_col4 = st.columns(4)
    with rule_stat_col1:
        st.metric("Tổng số luật kiểm tra", summary.get("total_rules", 0))
    with rule_stat_col2:
        st.metric("Luật Thỏa mãn (Passed)", summary.get("passed", 0))
    with rule_stat_col3:
        st.metric("Vi phạm (Errors)", summary.get("errors", 0))
    with rule_stat_col4:
        st.metric("Cảnh báo (Warnings)", summary.get("warnings", 0))

    # Bảng chi tiết toàn bộ các luật
    details = validation.get("rules", validation.get("details", []))
    if details:
        st.markdown("#### 📋 Chi tiết kết quả kiểm tra từng luật quy chế:")
        
        filter_status = st.selectbox("Lọc kết quả kiểm tra:", ["Tất cả các luật", "Chỉ hiển thị Lỗi (ERROR)", "Chỉ hiển thị Cảnh báo (WARNING)", "Chỉ hiển thị Đạt (PASSED)"])

        rule_rows = []
        for r in details:
            passed = r.get("passed", False)
            sev = r.get("severity", "INFO")

            if filter_status == "Chỉ hiển thị Lỗi (ERROR)" and (passed or sev != "ERROR"):
                continue
            if filter_status == "Chỉ hiển thị Cảnh báo (WARNING)" and (passed or sev != "WARNING"):
                continue
            if filter_status == "Chỉ hiển thị Đạt (PASSED)" and not passed:
                continue

            rule_rows.append({
                "Mã luật": r.get("rule_id"),
                "Tên quy tắc": r.get("name"),
                "Mức độ": "❌ ERROR" if sev == "ERROR" and not passed else ("⚠️ WARNING" if sev == "WARNING" and not passed else "ℹ️ INFO"),
                "Trạng thái": "✅ ĐẠT" if passed else "❌ KHÔNG ĐẠT",
                "Thông điệp kiểm tra / Lý do": r.get("message"),
                "Trường liên quan": r.get("field", ""),
                "Giá trị thực tế": str(r.get("value", ""))
            })

        if rule_rows:
            st.dataframe(pd.DataFrame(rule_rows), use_container_width=True)
        else:
            st.success("Không có vi phạm nào trong bộ lọc đã chọn!")


# ---------------------------------------------------------------------
# TAB 4: BENCHMARK NGHIÊN CỨU & ĐỐI CHỨNG TOÀN DIỆN (RQ1 – RQ5, TUẦN 8)
# ---------------------------------------------------------------------
with tab4:
    st.subheader("🔬 Tổng hợp Kết quả Thực nghiệm Khoa học Đề tài (Đồng bộ Tuần 8)")
    st.info("📌 **Lưu ý phân biệt:** Toàn bộ bảng biểu và con số ở Tab 4 là **kết quả tổng hợp cố định từ bộ thực nghiệm nghiên cứu (RQ1 – RQ5)** đọc từ các file CSV trên đĩa, độc lập với hồ sơ bạn đang mở ở Tab 1–3.")
    st.markdown("""
    Trang này tổng hợp toàn bộ kết quả thực nghiệm định lượng đã kiểm chứng từ đĩa cứng cho 5 Câu hỏi Nghiên cứu (**RQ1 – RQ5**),
    đồng nhất 100% với cuốn Bản thảo Tiểu luận Word và Slide bảo vệ Hội đồng (HKI 2026–2027).
    """)
    art_v2_dir = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
    vietocr_art_dir = os.path.join(BASE_DIR, "HCMUTE_VietOCR_Finetuned_Artifacts")

    # =====================================================================
    # KHỐI 1: RQ1 - FINE-TUNING VIETOCR
    # =====================================================================
    st.markdown("### 1️⃣ Câu hỏi Nghiên cứu 1 (RQ1 — Fine-tuning VietOCR VGG19-BN + Transformer)")
    st.markdown("*Tinh chỉnh 12.000 iterations (OneCycleLR `max_lr = 1e-4`, `batch = 32`) chuyên biệt cho biểu mẫu học vụ HCMUTE.*")

    col_rq1_1, col_rq1_2 = st.columns([1, 1])
    with col_rq1_1:
        rq1_csv_path = os.path.join(vietocr_art_dir, "vietocr_research_question_1_results.csv")
        if os.path.exists(rq1_csv_path):
            df_rq1 = pd.read_csv(rq1_csv_path)
            st.markdown("**Bảng số liệu đối chứng độc lập trên 867 mẫu kiểm thử:**")
            st.dataframe(df_rq1, use_container_width=True)
            st.success("🎯 **Kết luận RQ1:** Exact Match tăng từ **51.67% lên 69.78% (+18.11%, từ 448 lên 605/867 mẫu đúng tuyệt đối)** và tỷ lệ lỗi ký tự CER giảm từ **50.62% xuống 42.98% (-7.64%)**.")
    with col_rq1_2:
        rq1_chart_path = os.path.join(vietocr_art_dir, "vietocr_comparison_chart.png")
        if os.path.exists(rq1_chart_path):
            st.image(rq1_chart_path, caption="Hình 3.1: Biểu đồ đối chứng VietOCR Baseline vs Fine-tuned trên 867 mẫu test", use_container_width=True)

    st.markdown("---")

    # =====================================================================
    # KHỐI 2: RQ2 - YOLOv11n DOMAIN ADAPTATION
    # =====================================================================
    st.markdown("### 2️⃣ Câu hỏi Nghiên cứu 2 (RQ2 — YOLOv11n Domain Adaptation)")
    st.markdown("*Huấn luyện 2 giai đoạn trên Kaggle GPU T4 (`imgsz = 1024` nền → `imgsz = 1280` Domain Adaptation, `AdamW lr0 = 0.0008`, `degrees = 4.0°`, `mosaic = 0.3`).*")

    col_rq2_1, col_rq2_2 = st.columns([1, 1])
    with col_rq2_1:
        rq2_csv_path = os.path.join(art_v2_dir, "domain_adaptation_rq2_results.csv")
        if os.path.exists(rq2_csv_path):
            df_rq2 = pd.read_csv(rq2_csv_path)
            st.markdown("**Zero-shot vs Domain-Adapted (Tập test camera độc lập N = 17, Zero Leakage):**")
            st.dataframe(df_rq2, use_container_width=True)
            st.info("ℹ️ **Phương pháp luận:** mAP@0.5 tăng từ **10.53% lên 34.72% (+24.19%, gấp 3.30×)**, Recall tăng **14.89% → 34.11% (+19.22%)**, Precision tăng **29.19% → 40.48% (+11.29%)**. Các ô bảng nhỏ (`credits`, `score`, `course_code`) được bổ trợ bằng bộ căn đường kẻ dọc OpenCV.")
    with col_rq2_2:
        rq2_chart_path = os.path.join(art_v2_dir, "domain_adaptation_comparison_chart.png")
        if os.path.exists(rq2_chart_path):
            st.image(rq2_chart_path, caption="Hình 3.2: So sánh hiệu năng phát hiện bố cục trước và sau Thích nghi miền", use_container_width=True)

    per_class_csv_path = os.path.join(art_v2_dir, "domain_adaptation_per_class.csv")
    train_curve_path = os.path.join(art_v2_dir, "training_results_curves.png")
    with st.expander("📋 Xem hiệu năng chi tiết 18 lớp đối tượng & Đường cong huấn luyện 50 Epochs"):
        if os.path.exists(per_class_csv_path):
            st.dataframe(pd.read_csv(per_class_csv_path), use_container_width=True)
        if os.path.exists(train_curve_path):
            st.image(train_curve_path, caption="Hình 3.3: Hàm mất mát (box/cls/dfl) và đường cong mAP qua 50 epochs", use_container_width=True)

    st.markdown("---")

    # =====================================================================
    # KHỐI 3: RQ3 - KIỂM THỬ MÙ ĐẦU-CUỐI 3 TẦNG (STRICTLY BLIND HOLD-OUT v2)
    # =====================================================================
    st.markdown("### 3️⃣ Câu hỏi Nghiên cứu 3 (RQ3 — Kiểm thử mù đầu-cuối 3 tầng, Đóng băng mã nguồn)")
    st.markdown("*Tầng 1 (`frozen_clean`) & Tầng 2 (`frozen_simscan`) dùng 30 hồ sơ hoàn toàn mới (`BTEST_001`–`030`, seed `20261123`, chạy đúng 1 lần duy nhất); Tầng 3 (`real_scanned`) là stress-test thực địa trên 30 tờ giấy chụp camera cầm tay (`FTEST_001`–`030`).*")

    t3_c1, t3_c2, t3_c3, t3_c4 = st.columns(4)
    with t3_c1:
        st.metric("📄 Tầng 1: Tài liệu số (BTEST)", "75.14%", "Thẩm định pre-HITL: 20/30 (66.67%)")
    with t3_c2:
        st.metric("🖨️ Tầng 2: Mô phỏng quét (BTEST)", "73.86%", "Chỉ giảm -1.28% | pre-HITL: 18/30 (60.0%)")
    with t3_c3:
        st.metric("📱 Tầng 3: Camera cầm tay (FTEST)", "52.15%", "Tăng từ 17.48% (thô) | pre-HITL: 2→8/30")
    with t3_c4:
        st.metric("🔏 Dấu hiệu chữ ký & mộc đỏ", "100.0%", "27/27 trên cả Tầng 1 & Tầng 2 | Mộc đỏ 27/27 Tầng 3")

    chart_fields_3t = os.path.join(art_v2_dir, "week7_field_accuracy_3tiers.png")
    chart_verdict_3t = os.path.join(art_v2_dir, "week7_verdict_3tiers_overview.png")
    c3_img1, c3_img2 = st.columns([1.35, 1])
    with c3_img1:
        if os.path.exists(chart_fields_3t):
            st.image(chart_fields_3t, caption="Hình 3.4: Độ chính xác trích xuất từng trường trên 3 tầng đánh giá", use_container_width=True)
    with c3_img2:
        if os.path.exists(chart_verdict_3t):
            st.image(chart_verdict_3t, caption="Hình 3.5: Tổng quan phán quyết pre-HITL và cấp trường 3 tầng", use_container_width=True)

    st.success(
        "📌 **Phạm vi triển khai chuẩn khuyến nghị:** Quét đơn học vụ giấy (`T01`–`T09`) bằng máy scan văn phòng hoặc ứng dụng **CamScanner / Adobe Scan**, "
        "và nộp trực tiếp file PDF/ảnh xuất từ cổng thông tin sinh viên đối với bảng điểm (`T10`), kết hợp hậu kiểm HITL."
    )

    f_clean_csv = os.path.join(art_v2_dir, "final_blind_test_frozen_clean_field_accuracy.csv")
    f_sim_csv = os.path.join(art_v2_dir, "final_blind_test_frozen_simscan_field_accuracy.csv")
    f_real_csv = os.path.join(art_v2_dir, "final_blind_test_real_scanned_field_accuracy.csv")
    if os.path.exists(f_clean_csv) and os.path.exists(f_sim_csv) and os.path.exists(f_real_csv):
        dfc = pd.read_csv(f_clean_csv)
        dfs = pd.read_csv(f_sim_csv)
        dfr = pd.read_csv(f_real_csv)
        df_3t = pd.DataFrame({
            "Trường dữ liệu": dfc["Ten_Truong"],
            "Tầng 1: frozen_clean (BTEST)": dfc["So_Dung_Tren_Tong"] + " (" + dfc["Exact_Match_%"].astype(str) + "%)",
            "Tầng 2: frozen_simscan (BTEST)": dfs["So_Dung_Tren_Tong"] + " (" + dfs["Exact_Match_%"].astype(str) + "%)",
            "Tầng 3: real_scanned (FTEST)": dfr["So_Dung_Tren_Tong"] + " (" + dfr["Exact_Match_%"].astype(str) + "%)",
        })
        st.markdown("**Bảng đối chiếu chi tiết từng trường trên cả 3 tầng đánh giá (N = 30 hồ sơ/tầng):**")
        st.dataframe(df_3t, use_container_width=True)

    with st.expander("⚠️ Xem chi tiết danh sách ca sai lệch / cần HITL trên Blind Test v2 (BTEST) & Stress-test (FTEST)"):
        for lbl, fn in [
            ("Tầng 1 — frozen_clean (BTEST_001–030)", "final_blind_test_frozen_clean_failure_cases.csv"),
            ("Tầng 2 — frozen_simscan (BTEST_001–030)", "final_blind_test_frozen_simscan_failure_cases.csv"),
            ("Tầng 3 — real_scanned (FTEST_001–030)", "final_blind_test_real_scanned_failure_cases.csv"),
        ]:
            fp = os.path.join(art_v2_dir, fn)
            if os.path.exists(fp):
                st.markdown(f"**{lbl}:**")
                st.dataframe(pd.read_csv(fp), use_container_width=True)

    st.markdown("---")

    # =====================================================================
    # KHỐI 4: RQ4 - RULE ENGINE 60 CA BIÊN & THỰC NGHIỆM HITL 90 LƯỢT THẬT
    # =====================================================================
    st.markdown("### 4️⃣ Câu hỏi Nghiên cứu 4 (RQ4 — Rule Engine 60 ca biên & Thực nghiệm HITL 90 lượt thật)")
    st.markdown("*Tách bạch độ an toàn tất định của Rule Engine (60 ca biên) với kết quả bấm giờ đối chứng chéo 90 lượt thực tế (`N = 3` người, 45 `MANUAL` + 45 `AI_HITL`, 0 vi phạm Memory Bias).*")

    # 4A. Rule Engine 60 ca biên
    boundary_csv_path = os.path.join(art_v2_dir, "rule_engine_boundary_test_results.csv")
    if os.path.exists(boundary_csv_path):
        st.markdown("#### ⚖️ A. Kiểm thử đơn vị độc lập Rule Engine (60 ca biên — `test_rule_engine_boundary.py`)")
        col_b1, col_b2, col_b3, col_b4 = st.columns(4)
        with col_b1:
            st.metric("🎯 Độ chính xác 60 ca biên", "100.0%", "60 / 60 ca khớp tuyệt đối")
        with col_b2:
            st.metric("🛡️ Tỷ lệ chấp thuận sai (FAR)", "0.00%", "0 / 42 ca vi phạm bị lọt")
        with col_b3:
            st.metric("✅ Tỷ lệ từ chối sai (FRR)", "0.00%", "0 / 18 ca chuẩn bị bác bỏ oan")
        with col_b4:
            st.metric("🚨 Kích hoạt chuyển HITL", "100.0%", "42 / 42 ca bất thường chuyển HITL")
        with st.expander("📋 Xem bảng chi tiết 60 ca kiểm thử biên Rule Engine"):
            st.dataframe(pd.read_csv(boundary_csv_path), use_container_width=True)

    # 4B. Thực nghiệm HITL 90 lượt thật
    st.markdown("#### ⏱️ B. Thực nghiệm bấm giờ HITL đối chứng chéo 90 lượt thật (`hitl_raw_timing_logs.csv`)")
    h_c1, h_c2, h_c3, h_c4 = st.columns(4)
    with h_c1:
        st.metric("🧑‍💻 Giảm công sức thao tác người", "-66.11% TV", "105.50s → 35.75s (Review+Edit+Confirm) | TB -61.91%")
    with h_c2:
        st.metric("⏱️ Tổng thời gian (gồm chờ AI)", "-13.42% TV", "105.71s → 91.52s (AI chạy đồng bộ TB 58.5s)")
    with h_c3:
        st.metric("🤖 Tự động hóa cấp trường", "98.21%", "1.368/1.393 ô không cần sửa | TB 0.56 ô sửa/hồ sơ")
    with h_c4:
        st.metric("🛡️ Chặn vi phạm thật (FTEST_012/021)", "3 / 3 (0% FAR)", "MANUAL bỏ sót MSSV 7 số FTEST_021 ở 2/2 lượt!")

    hitl_chart_path = os.path.join(art_v2_dir, "week8_hitl_90trials_analysis.png")
    if os.path.exists(hitl_chart_path):
        st.image(hitl_chart_path, caption="Hình 3.6: Phân rã 5 giai đoạn thời gian và so sánh trung vị theo từng người tham gia (90 lượt đo thật)", use_container_width=True)

    hitl_sum_csv = os.path.join(art_v2_dir, "hitl_fair_trial_summary.csv")
    hitl_part_csv = os.path.join(art_v2_dir, "hitl_fair_trial_per_participant.csv")
    col_h1, col_h2 = st.columns([1.2, 1])
    with col_h1:
        if os.path.exists(hitl_sum_csv):
            st.markdown("**Bảng tổng hợp 90 lượt đo (`hitl_fair_trial_summary.csv`):**")
            st.dataframe(pd.read_csv(hitl_sum_csv), use_container_width=True)
    with col_h2:
        if os.path.exists(hitl_part_csv):
            st.markdown("**Kết quả theo từng người tham gia (`N = 3`):**")
            st.dataframe(pd.read_csv(hitl_part_csv), use_container_width=True)

    st.info(
        "📌 **Phân tích trung thực kết quả 90 lượt HITL:**\n"
        "- **Tách nút thắt đồng bộ:** 59.6% tổng thời gian `AI_HITL` (`58.5s / 98.1s`) là ngồi chờ AI suy luận đồng bộ. Khi triển khai hàng đợi chạy nền bất đồng bộ (Async Queue), cán bộ chỉ mất **35.75 giây trung vị** (`-66.11%`) cho mỗi hồ sơ.\n"
        "- **An toàn quy chế:** Trên hồ sơ gài lỗi `FTEST_021` (MSSV 7 chữ số `2211590`), quy trình nhập tay `MANUAL` bỏ sót ở **2/2 lượt** (duyệt sai `VALID`), còn `AI_HITL` chặn đúng `INVALID` (**0% FAR**).\n"
        "- **Giải trình Post-HITL Independent GT (`27/45` tuyệt đối, `33/45` phán quyết):** 17/18 ca lệch gồm 5 ca `T06_BAN_SAO_SO_GOC` (phôi giấy không in ô MSSV) và 12 ca cảnh báo bảo thủ (lỗi OCR `@→0` rò chữ `hcmute` sang `[R1B]` trên `T03`, và danh mục CTĐT mẫu chưa có `ENGL430437/ENGL530537` ở `[R41]` trên `T07`); chỉ 1 ca người đo quên sửa (`FTEST_003`)."
    )

    raw_hitl_csv = os.path.join(art_v2_dir, "hitl_raw_timing_logs.csv")
    if os.path.exists(raw_hitl_csv):
        df_raw_hitl = pd.read_csv(raw_hitl_csv)
        with st.expander(f"📝 Xem toàn bộ nhật ký bấm giờ thô (`hitl_raw_timing_logs.csv` — {len(df_raw_hitl)} lượt đo)"):
            st.dataframe(df_raw_hitl, use_container_width=True)

    with st.expander("🗂️ Tham khảo lịch sử bóc tách lỗi giai đoạn phát triển (N = 17 hồ sơ camera)"):
        val_acc_csv_path = os.path.join(art_v2_dir, "validation_accuracy_before_after.csv")
        failure_csv_path = os.path.join(art_v2_dir, "failure_cases_catalog.csv")
        if os.path.exists(val_acc_csv_path):
            st.dataframe(pd.read_csv(val_acc_csv_path), use_container_width=True)
        if os.path.exists(failure_csv_path):
            st.dataframe(pd.read_csv(failure_csv_path), use_container_width=True)

    st.markdown("---")

    # =====================================================================
    # KHỐI 5: RQ5 - ONNX RUNTIME, ĐỘ TRUNG THỰC & ĐỘ TRỄ END-TO-END
    # =====================================================================
    st.markdown("### 5️⃣ Câu hỏi Nghiên cứu 5 (RQ5 — ONNX Runtime, Độ trung thực & Độ trễ End-to-End)")
    st.markdown("*Đo lặp 50 lần cho riêng tầng YOLOv11n (`Batch Size = 1`) và đo thực tế toàn quy trình End-to-End trên CPU `Intel Core i5-12500H` vs GPU `NVIDIA RTX 3050 Ti`.*")

    b_c1, b_c2, b_c3, b_c4 = st.columns(4)
    with b_c1:
        st.metric("⚡ YOLO ONNX (CPU 1280/640)", "208.97 / 43.24 ms", "Nhanh hơn 1.22× – 2.47× vs PyTorch CPU")
    with b_c2:
        st.metric("🚀 YOLO ONNX (GPU 640px)", "10.67 ms (93.7 FPS)", "Nhanh hơn 1.81× vs PyTorch GPU")
    with b_c3:
        st.metric("⏱️ Toàn trình End-to-End (1280px)", "8.1–15.7s GPU", "CPU văn phòng: 28.8–80.2s (tùy số dòng OCR)")
    with b_c4:
        st.metric("🎯 Độ trung thực PT ↔ ONNX", "100.0% (98/98 hộp)", "Mean IoU = 1.000 | Δconf ≤ 3×10⁻⁶")

    onnx_bench_csv = os.path.join(art_v2_dir, "yolo_pytorch_vs_onnx_benchmark.csv")
    if os.path.exists(onnx_bench_csv):
        st.markdown("**A. Benchmark riêng tầng YOLOv11n — PyTorch (`.pt`) vs ONNX (`.onnx`), 50 lần lặp:**")
        st.dataframe(pd.read_csv(onnx_bench_csv), use_container_width=True)

    e2e_hw_csv = os.path.join(art_v2_dir, "end_to_end_latency_hardware_benchmark.csv")
    fidelity_csv = os.path.join(art_v2_dir, "pytorch_vs_onnx_fidelity_check.csv")
    col_hw1, col_hw2 = st.columns([1.3, 1])
    with col_hw1:
        if os.path.exists(e2e_hw_csv):
            st.markdown("**B. Độ trễ toàn quy trình End-to-End (CPU vs GPU, `imgsz = 1280`):**")
            st.dataframe(pd.read_csv(e2e_hw_csv), use_container_width=True)
    with col_hw2:
        if os.path.exists(fidelity_csv):
            st.markdown("**C. Kiểm chứng độ trung thực PyTorch ↔ ONNX (4 mẫu đa dạng):**")
            st.dataframe(pd.read_csv(fidelity_csv), use_container_width=True)



# =====================================================================
# 7. FOOTER CHUẨN HỌC THUẬT
# =====================================================================
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; color: #6C7A89; font-size: 13px; padding: 10px 0;">
    <strong>HCMUTE DocAI</strong> – Đề tài Tiểu luận chuyên ngành AI (HKI 2026-2027) | {SCHOOL_NAME}<br>
    GVHD: TS. Bùi Mạnh Quân | Nhóm tác giả: Nguyễn Bách Tùng (23110166) - Nguyễn Hưng Nguyên - Trần Cẩm Long
</div>
""", unsafe_allow_html=True)

