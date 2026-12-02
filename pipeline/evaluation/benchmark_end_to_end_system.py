# -*- coding: utf-8 -*-
"""
End-to-End Hardware Latency & PyTorch vs ONNX Fidelity Benchmark (Week 7).
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)

Đáp ứng trực tiếp Góp ý số 6 của TS. Bùi Mạnh Quân:
1. Ghi nhận tự động cấu hình máy thực tế (CPU, RAM, GPU, OS, phiên bản PyTorch/ONNXRuntime, batch_size=1).
2. Đo độ trễ phân tách từng tầng trong toàn bộ quy trình End-to-End trên cùng thiết bị:
   - YOLO Layout Detection (ms)
   - OCR + Hậu xử lý / Khôi phục bảng (ms) & số lượt gọi VietOCR
   - Rule Engine (ms)
   - Tổng thời gian End-to-End thực tế (s)
3. So sánh PyTorch (.pt) vs ONNX (.onnx) trên cả CPU (mô phỏng máy văn phòng không GPU) và GPU.
4. Kiểm tra độ sai khác đầu ra (Output Fidelity Check): số lượng box, IoU trung bình các box khớp,
   chênh lệch độ tin cậy tối đa và tính nhất quán phán quyết của Rule Engine.
"""

import os
import sys
import time
import platform
import shutil
import numpy as np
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

# Keep Ultralytics config inside local .temp so sandboxed runs never touch AppData\Roaming
_yolo_cfg_dir = os.path.join(BASE_DIR, ".temp", "ultralytics")
os.makedirs(_yolo_cfg_dir, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", _yolo_cfg_dir)

# Ensure CUDA DLL path from torch is visible to ONNXRuntime on Windows
torch_lib = os.path.join(os.path.dirname(torch.__file__), "lib")
if os.path.exists(torch_lib):
    os.environ["PATH"] = torch_lib + os.pathsep + os.environ.get("PATH", "")
    if hasattr(os, "add_dll_directory"):
        try:
            os.add_dll_directory(torch_lib)
        except Exception:
            pass

import onnxruntime as ort
from ultralytics import YOLO
from pipeline.core.inference_engine import (
    DocumentLayoutAndOCR,
    DOMAIN_ADAPTED_V2_YOLO_WEIGHTS,
    DOMAIN_ADAPTED_V2_ONNX_WEIGHTS,
    DEFAULT_OCR_WEIGHTS,
)

ARTIFACT_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
DEMO_ARTIFACT_DIR = os.path.join(
    BASE_DIR, "HCMUTE_DocAI_Demo_Package", "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2"
)


def get_hardware_profile():
    cpu_name = platform.processor()
    if sys.platform == "win32":
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            )
            cpu_name = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except Exception:
            pass

    ram_gb = "N/A"
    try:
        import ctypes
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        mem = MEMORYSTATUSEX()
        mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
            ram_gb = f"{mem.ullTotalPhys / (1024**3):.1f} GB"
    except Exception:
        pass

    gpu_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None (CPU Only)"
    return {
        "os": platform.platform(),
        "cpu": cpu_name,
        "cpu_cores_logical": os.cpu_count(),
        "ram": ram_gb,
        "gpu": gpu_name,
        "torch_version": torch.__version__,
        "onnxruntime_version": ort.__version__,
        "batch_size": 1,
    }


def _compute_iou(box_a, box_b):
    xa1, ya1, xa2, ya2 = box_a
    xb1, yb1, xb2, yb2 = box_b
    ix1, iy1 = max(xa1, xb1), max(ya1, yb1)
    ix2, iy2 = min(xa2, xb2), min(ya2, yb2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    area_a = max(0.0, xa2 - xa1) * max(0.0, ya2 - ya1)
    area_b = max(0.0, xb2 - xb1) * max(0.0, yb2 - yb1)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def run_fidelity_check(pt_path, onnx_path, test_images, imgsz=1280, conf=0.35):
    print("\n" + "=" * 80)
    print("🔍 PHẦN 1: KIỂM TRA SAI KHÁC ĐẦU RA PYTORCH (.pt) VS ONNX (.onnx)")
    print("=" * 80)

    model_pt = YOLO(pt_path, task="detect")
    model_onnx = YOLO(onnx_path, task="detect")

    # Also build lightweight rule verdict comparison via CPU engines
    eng_pt = DocumentLayoutAndOCR(
        yolo_model_path=pt_path,
        ocr_weights_path=DEFAULT_OCR_WEIGHTS,
        device="cpu",
        conf_threshold=conf,
        imgsz=imgsz,
    )
    eng_onnx = DocumentLayoutAndOCR(
        yolo_model_path=onnx_path,
        ocr_weights_path=DEFAULT_OCR_WEIGHTS,
        device="cpu",
        conf_threshold=conf,
        imgsz=imgsz,
    )

    rows = []
    for label, img_path in test_images:
        if not os.path.exists(img_path):
            continue
        r_pt = model_pt.predict(img_path, imgsz=imgsz, conf=conf, device="cpu", verbose=False)[0]
        r_ox = model_onnx.predict(img_path, imgsz=imgsz, conf=conf, device="cpu", verbose=False)[0]

        b_pt = r_pt.boxes.xyxy.cpu().numpy() if r_pt.boxes is not None else np.zeros((0, 4))
        c_pt = r_pt.boxes.conf.cpu().numpy() if r_pt.boxes is not None else np.zeros((0,))
        k_pt = r_pt.boxes.cls.cpu().numpy().astype(int) if r_pt.boxes is not None else np.zeros((0,), dtype=int)

        b_ox = r_ox.boxes.xyxy.cpu().numpy() if r_ox.boxes is not None else np.zeros((0, 4))
        c_ox = r_ox.boxes.conf.cpu().numpy() if r_ox.boxes is not None else np.zeros((0,))
        k_ox = r_ox.boxes.cls.cpu().numpy().astype(int) if r_ox.boxes is not None else np.zeros((0,), dtype=int)

        used_ox = set()
        ious = []
        conf_diffs = []
        for i in range(len(b_pt)):
            best_iou = 0.0
            best_j = -1
            for j in range(len(b_ox)):
                if j in used_ox or k_pt[i] != k_ox[j]:
                    continue
                iou = _compute_iou(b_pt[i], b_ox[j])
                if iou > best_iou:
                    best_iou = iou
                    best_j = j
            if best_j >= 0 and best_iou >= 0.5:
                used_ox.add(best_j)
                ious.append(best_iou)
                conf_diffs.append(abs(float(c_pt[i]) - float(c_ox[best_j])))

        # End-to-end verdict consistency check
        out_pt = eng_pt.process_document(img_path, validate=True)
        out_ox = eng_onnx.process_document(img_path, validate=True)
        st_pt = out_pt.get("validation", {}).get("status", "N/A")
        st_ox = out_ox.get("validation", {}).get("status", "N/A")
        id_pt = out_pt.get("entities", {}).get("student_id", "")
        id_ox = out_ox.get("entities", {}).get("student_id", "")

        mean_iou = float(np.mean(ious)) if ious else 0.0
        max_cdiff = float(np.max(conf_diffs)) if conf_diffs else 0.0
        match_rate = (len(ious) / max(1, max(len(b_pt), len(b_ox)))) * 100.0

        row = {
            "Sample_Label": label,
            "File": os.path.basename(img_path),
            "Boxes_PyTorch": int(len(b_pt)),
            "Boxes_ONNX": int(len(b_ox)),
            "Matched_Boxes_IoU>=0.5": int(len(ious)),
            "Box_Match_Rate_%": round(match_rate, 2),
            "Mean_IoU_Matched": round(mean_iou, 5),
            "Max_Conf_Diff": round(max_cdiff, 6),
            "StudentID_PyTorch": id_pt,
            "StudentID_ONNX": id_ox,
            "Verdict_PyTorch": st_pt,
            "Verdict_ONNX": st_ox,
            "Verdict_Identical": (st_pt == st_ox),
        }
        rows.append(row)
        print(
            f"  [{label}] boxes PT={len(b_pt)} vs ONNX={len(b_ox)} | "
            f"matched={len(ious)} ({match_rate:.1f}%) | MeanIoU={mean_iou:.5f} | "
            f"MaxConfDiff={max_cdiff:.6f} | Verdict: {st_pt} vs {st_ox}"
        )

    df = pd.DataFrame(rows)
    out_csv = os.path.join(ARTIFACT_DIR, "pytorch_vs_onnx_fidelity_check.csv")
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    if os.path.exists(DEMO_ARTIFACT_DIR):
        shutil.copy2(out_csv, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(out_csv)))
    print(f"💾 Đã lưu kiểm tra sai khác đầu ra: {out_csv}")
    return df


def run_e2e_hardware_benchmark(pt_path, onnx_path, test_images, hw_profile, imgsz=1280, conf=0.35):
    print("\n" + "=" * 80)
    print("⏱️ PHẦN 2: ĐO ĐỘ TRỄ TOÀN QUY TRÌNH END-TO-END (YOLO + CROP + VIETOCR + RULE ENGINE)")
    print("=" * 80)
    print(f"  CPU : {hw_profile['cpu']} ({hw_profile['cpu_cores_logical']} luồng)")
    print(f"  RAM : {hw_profile['ram']}")
    print(f"  GPU : {hw_profile['gpu']}")
    print(f"  OS  : {hw_profile['os']}")
    print(f"  Batch Size: {hw_profile['batch_size']} | imgsz: {imgsz}")

    configs = [
        ("PyTorch (.pt)", pt_path, "cpu", f"CPU ({hw_profile['cpu']})"),
        ("ONNX (.onnx)", onnx_path, "cpu", f"CPU ({hw_profile['cpu']})"),
    ]
    if torch.cuda.is_available():
        configs.extend([
            ("PyTorch (.pt)", pt_path, "cuda:0", f"GPU ({hw_profile['gpu']})"),
            ("ONNX (.onnx)", onnx_path, "cuda:0", f"GPU ({hw_profile['gpu']})"),
        ])

    rows = []
    for engine_label, weights_path, device, hw_desc in configs:
        print(f"\n🚀 Cấu hình: {engine_label} | {hw_desc} (device={device})")
        engine = DocumentLayoutAndOCR(
            yolo_model_path=weights_path,
            ocr_weights_path=DEFAULT_OCR_WEIGHTS,
            device=device,
            conf_threshold=conf,
            imgsz=imgsz,
        )

        # Instrument _ocr_crop, _ocr_batch, rule_engine.validate, and callable yolo_model
        orig_ocr = engine._ocr_crop
        orig_ocr_batch = getattr(engine, "_ocr_batch", None)
        orig_validate = engine.rule_engine.validate
        orig_yolo = engine.yolo_model

        stage_timers = {"yolo_s": 0.0, "ocr_s": 0.0, "ocr_calls": 0, "rule_s": 0.0}

        class _TimedYOLO:
            def __init__(self, inner):
                self._inner = inner
                self.names = getattr(inner, "names", {})

            def __call__(self, *args, **kwargs):
                if "device" not in kwargs:
                    kwargs["device"] = device
                if "cuda" in device and torch.cuda.is_available():
                    torch.cuda.synchronize()
                t0 = time.perf_counter()
                res = self._inner(*args, **kwargs)
                if "cuda" in device and torch.cuda.is_available():
                    torch.cuda.synchronize()
                stage_timers["yolo_s"] += (time.perf_counter() - t0)
                return res

            def __getattr__(self, name):
                return getattr(self._inner, name)

        def timed_ocr(*args, **kwargs):
            if "cuda" in device and torch.cuda.is_available():
                torch.cuda.synchronize()
            t0 = time.perf_counter()
            res = orig_ocr(*args, **kwargs)
            if "cuda" in device and torch.cuda.is_available():
                torch.cuda.synchronize()
            stage_timers["ocr_s"] += (time.perf_counter() - t0)
            stage_timers["ocr_calls"] += 1
            return res

        def timed_ocr_batch(crops_pil, *args, **kwargs):
            if "cuda" in device and torch.cuda.is_available():
                torch.cuda.synchronize()
            t0 = time.perf_counter()
            res = orig_ocr_batch(crops_pil, *args, **kwargs)
            if "cuda" in device and torch.cuda.is_available():
                torch.cuda.synchronize()
            stage_timers["ocr_s"] += (time.perf_counter() - t0)
            stage_timers["ocr_calls"] += len(crops_pil) if crops_pil else 0
            return res

        def timed_validate(*args, **kwargs):
            t0 = time.perf_counter()
            res = orig_validate(*args, **kwargs)
            stage_timers["rule_s"] += (time.perf_counter() - t0)
            return res

        engine.yolo_model = _TimedYOLO(orig_yolo)
        engine._ocr_crop = timed_ocr
        if orig_ocr_batch is not None:
            engine._ocr_batch = timed_ocr_batch
        engine.rule_engine.validate = timed_validate

        # Warmup 1 pass on first valid image
        for _, p in test_images:
            if os.path.exists(p):
                _ = engine.process_document(p, validate=True)
                break

        for sample_label, img_path in test_images:
            if not os.path.exists(img_path):
                continue
            stage_timers["yolo_s"] = 0.0
            stage_timers["ocr_s"] = 0.0
            stage_timers["ocr_calls"] = 0
            stage_timers["rule_s"] = 0.0

            if "cuda" in device and torch.cuda.is_available():
                torch.cuda.synchronize()
            t_start = time.perf_counter()
            res = engine.process_document(img_path, validate=True)
            if "cuda" in device and torch.cuda.is_available():
                torch.cuda.synchronize()
            total_s = time.perf_counter() - t_start

            yolo_ms = stage_timers["yolo_s"] * 1000.0
            ocr_ms = stage_timers["ocr_s"] * 1000.0
            rule_ms = stage_timers["rule_s"] * 1000.0
            other_ms = max(0.0, total_s * 1000.0 - yolo_ms - ocr_ms - rule_ms)
            ocr_calls = stage_timers["ocr_calls"]
            e2e_fps = 1.0 / max(1e-6, total_s)
            status = res.get("validation", {}).get("status", "N/A")

            rows.append({
                "Layout_Engine": engine_label,
                "Device": "GPU" if "cuda" in device else "CPU",
                "Hardware_Spec": hw_desc,
                "RAM": hw_profile["ram"],
                "Batch_Size": 1,
                "Resolution_imgsz": imgsz,
                "Sample_Type": sample_label,
                "File": os.path.basename(img_path),
                "YOLO_Layout_ms": round(yolo_ms, 2),
                "VietOCR_Total_ms": round(ocr_ms, 2),
                "VietOCR_Calls": ocr_calls,
                "Rule_Engine_ms": round(rule_ms, 2),
                "Preprocess_And_Postprocess_ms": round(other_ms, 2),
                "EndToEnd_Total_s": round(total_s, 3),
                "EndToEnd_Throughput_DocsPerSec": round(e2e_fps, 3),
                "Status": status,
            })
            print(
                f"  • {sample_label:<24} | YOLO: {yolo_ms:6.1f} ms | "
                f"OCR ({ocr_calls:2d} crops): {ocr_ms:7.1f} ms | "
                f"Rule: {rule_ms:5.2f} ms | E2E: {total_s:5.2f}s ({status})"
            )

    df = pd.DataFrame(rows)
    out_csv = os.path.join(ARTIFACT_DIR, "end_to_end_latency_hardware_benchmark.csv")
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    if os.path.exists(DEMO_ARTIFACT_DIR):
        shutil.copy2(out_csv, os.path.join(DEMO_ARTIFACT_DIR, os.path.basename(out_csv)))
    print(f"\n💾 Đã lưu kết quả đo End-to-End thật: {out_csv}")
    return df


def main():
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    hw = get_hardware_profile()
    test_images = [
        ("Clean Scan Form (T01)", os.path.join(BASE_DIR, "dataset_yolo", "images", "test", "diem_i_sample_046.png")),
        ("Clean Scan Form (T05)", os.path.join(BASE_DIR, "dataset_yolo", "images", "test", "bao_luu_sample_024_p1.png")),
        ("Real Camera (T01)", os.path.join(BASE_DIR, "dataset_yolo_domain_adaptation", "images", "test", "REAL_005_IMG_2535.jpg")),
        ("Real Camera (T01 Hard)", os.path.join(BASE_DIR, "dataset_yolo_domain_adaptation", "images", "test", "REAL_009_IMG_2539.jpg")),
        ("Clean Transcript (T10)", os.path.join(BASE_DIR, "dataset_yolo_transcripts", "images", "test", "transcript_sample_046.png")),
    ]

    run_fidelity_check(
        DOMAIN_ADAPTED_V2_YOLO_WEIGHTS,
        DOMAIN_ADAPTED_V2_ONNX_WEIGHTS,
        test_images[:4],
    )
    run_e2e_hardware_benchmark(
        DOMAIN_ADAPTED_V2_YOLO_WEIGHTS,
        DOMAIN_ADAPTED_V2_ONNX_WEIGHTS,
        test_images,
        hw,
    )


if __name__ == "__main__":
    main()
