# HCMUTE DocAI — Hệ thống Nhận dạng, Trích xuất và Thẩm định Hồ sơ Học vụ bằng Học sâu

> **Tiểu luận chuyên ngành Trí tuệ Nhân tạo (GRPR471979)** — Học kỳ I, Năm học 2026–2027  
> **Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)** *(tiền thân: Trường ĐH Sư phạm Kỹ thuật TP.HCM)*

## Đề tài

**Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ của thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu**

---

## Nhóm thực hiện

| MSSV | Họ và tên | Vai trò |
|---|---|---|
| 23110166 | Nguyễn Bách Tùng | Nhóm trưởng |
| 23110035 | Nguyễn Hưng Nguyên | Thành viên |
| 23110122 | Trần Cẩm Long | Thành viên |

**Giảng viên hướng dẫn (GVHD):** TS. Bùi Mạnh Quân

---

## Kiến trúc hệ thống 5 tầng

Hệ thống tách bạch hoàn toàn **Tầng nhận thức xác suất (AI: YOLOv11n + VietOCR)** khỏi **Tầng phán quyết tất định (Academic Rule Engine)** và bao phủ đầy đủ **10 nhóm biểu mẫu học vụ HCMUTE (`T01`–`T10`)**:

```text
Ảnh tài liệu / PDF (đơn T01–T09 & bảng điểm T10)
        ↓
[Tầng 1] Auto Document Scanner (document_scanner.py)
         • Xoay EXIF • Dò 4 góc giấy • Nắn phẳng phối cảnh • Khử bóng Magic Color
        ↓
[Tầng 2] YOLOv11n Layout Detection — Domain-Adapted (PyTorch .pt / ONNX .onnx)
         • Định vị 18 lớp trường • Phân loại T01–T10 • Dấu hiệu chữ ký & mộc đỏ HSV
        ↓
[Tầng 3] VietOCR Fine-tuned (VGG19-BN + Transformer) & Căn cột bảng điểm OpenCV
         • Single-line Horizontal Slicing • Đường kẻ dọc Sobel X (_detect_transcript_vertical_gridlines)
        ↓
[Tầng 4] Academic Rule Engine tất định (rule_engine.py — 5 nhóm luật R1x–R5x)
         • Kiểm tra MSSV, SĐT, quy đổi điểm 10↔4↔chữ, danh mục CTĐT, mốc tên trường 01/01/2026
        ↓
[Tầng 5] Ứng dụng Web Streamlit & Hậu kiểm Human-in-the-Loop (app.py / hitl_timer_app.py)
         • Sửa trực tiếp ô cảnh báo • Tái thẩm định tức thì • Xuất báo cáo JSON / CSV
```

---

## Kết quả thực nghiệm đã kiểm chứng (Cập nhật Tuần 8 — 11/2026)

### 1. Huấn luyện học sâu (RQ1 & RQ2)

| Mô hình học sâu | Tập đánh giá độc lập | Baseline | Sau huấn luyện / Tinh chỉnh | Chênh lệch (Δ) |
|---|---|---|---|---|
| **VietOCR** (`VGG19-BN + Transformer`, 12.000 iters) | 867 mẫu crop học vụ | EM: `51.67%` (448/867)<br>CER: `50.62%` \| WER: `47.46%` | **EM: `69.78%` (605/867)**<br>CER: `42.98%` \| WER: `48.10%` | **+18.11% EM**<br>-7.64% CER |
| **YOLOv11n** (Base `imgsz=1024` → Domain Adaptation `imgsz=1280`, 50 epochs) | N = 17 ảnh camera độc lập (Zero Leakage) | mAP@0.5: `10.53%`<br>Recall: `14.89%` \| Prec: `29.19%` | **mAP@0.5: `34.72%`**<br>Recall: `34.11%` \| Prec: `40.48%` | **+24.19% mAP@0.5 (3.30×)**<br>+19.22% Recall |

### 2. Kiểm thử mù đầu-cuối 3 tầng (RQ3 — Đóng băng mã nguồn, chạy đúng 1 lần)

| Tầng đánh giá (N = 30 hồ sơ/tầng, T01–T10) | Thẩm định đúng (pre-HITL) | Chính xác cấp trường | Chữ ký (Presence) | Mộc đỏ (Presence) | FAR (lọt lỗi) |
|---|---|---|---|---|---|
| **Tầng 1 — Tài liệu số sạch (`frozen_clean`, BTEST)** | **20 / 30 (66.67%)** | **529 / 704 (75.14%)** | **27 / 27 (100%)** | **27 / 27 (100%)** | 1 / 2 (`BTEST_011`)* |
| **Tầng 2 — Mô phỏng quét nhẹ (`frozen_simscan`, BTEST)** | **18 / 30 (60.00%)** | **520 / 704 (73.86%)** | **27 / 27 (100%)** | **27 / 27 (100%)** | 1 / 2 (`BTEST_011`)* |
| **Tầng 3a — Ảnh chụp camera thô (`real_raw`, FTEST)** | 2 / 30 (6.67%) | 126 / 721 (17.48%) | 11 / 27 (40.74%) | 3 / 27 (11.11%) | 0 / 2 (0.00%) |
| **Tầng 3b — Camera + Auto Scanner (`real_scanned`, FTEST)** | 8 / 30 (26.67%) | 376 / 721 (52.15%) | 19 / 27 (70.37%) | **27 / 27 (100%)** | **0 / 2 (0.00%)** |

> **Phạm vi triển khai chuẩn khuyến nghị:** Từ chênh lệch giữa Tầng 1–2 (`75.14%` / `73.86%`) và Tầng 3 (`52.15%`), hệ thống khuyến nghị **quét đơn giấy (T01–T09) bằng máy scan văn phòng hoặc ứng dụng CamScanner / Adobe Scan** và **nộp trực tiếp tệp PDF/ảnh xuất từ cổng sinh viên đối với bảng điểm (T10)**.
>
> **Kiểm chứng hậu kiểm Positive + Negative KHÔNG VÒNG TRÒN cho Chữ ký & Mộc đỏ (162 lượt + ảnh chụp thật — chạy tái lập 100% bằng `python pipeline/evaluation/verify_sig_stamp_pos_neg.py`, dùng tọa độ xóa GT cố định `sig_stamp_ground_truth_boxes.json` xóa TB `1.07%` diện tích trang, xuất `signature_stamp_pos_neg_verification.csv`):**
> - **Ảnh chụp giấy thật demo (`demo_samples/FTEST_021_IMG_3008.jpg` — RAW và qua đúng hàm `default_scanner.scan()`):** sau khi nắn phẳng `(2200×2933 → 1741×2444)`, E2E OCR đọc đúng `MSSV = 2211590` (`INVALID`), ảnh gốc nhận đúng `1/1` chữ ký & `1/1` mộc; trên ảnh xóa `0.40%–0.79%` diện tích theo GT cố định, **bản cũ (`LEGACY pre-v2.4`) báo nhầm `6–7 ký, 2 mộc`**, còn **bản `v2.7` báo đúng `0/0`** và kích hoạt `[R32]`/`[R33]`.
> - **Tầng 1 (`BTEST_CLEAN`) & Tầng 2 (`BTEST_SIMSCAN`, 54 lượt/tầng):** trên cùng tập Negative GT độc lập, **bản cũ (`LEGACY`) chỉ đạt `0.0%` Sig TNR / `11.1%` Stamp TNR**; **bản `v2.7` đạt `100.0%` TNR (`27/27`)**, **Presence Recall `100.0%`**, **Exact-Count `100.0%` (`27/27`)**, chặn `[R32]`/`[R33]` `100%`.
> - **Tầng 3b (`FTEST_REAL_SCANNED`, 54 lượt ảnh chụp bản in đen trắng thực tế):** trên tập Negative GT độc lập, **bản cũ (`LEGACY`) chỉ đạt `11.1%` / `11.1%` TNR**; **bản `v2.7` đạt `100.0%` TNR (`27/27`)**, **Presence Recall `100.0%` (`27/27` ký, `24/24` mộc)**, **Exact-Count `88.9%` (`24/27`)** *(3 ca `T08` là `FTEST_022–024` có chữ ký Trưởng khoa đè trực tiếp trong mộc in đen trắng nên đếm `2/3` chữ ký ngoài)*, chặn `[R32]`/`[R33]` `100%`.
> - **Ghi chú phương pháp luận trung thực:** Đây là kiểm chứng hậu kiểm nội miền (in-domain post-audit verification) trên mẫu chữ ký vẽ sẵn, **tách biệt hoàn toàn khỏi kết quả kiểm thử mù đóng băng 1 lần chạy ban đầu (`20/30`, `75.14%`)**.
>
> **Bản vá hậu kiểm chống Fail-Open, đồng bộ danh mục & định vị HITL (`v2.7` — áp dụng cho bản Demo, hồi quy `23/30` sạch, `21/30` simscan, `0/2` FAR, KHÔNG gọi là kết quả mù):** Đồng bộ đủ 5 học phần Anh văn (`ENGL130137`–`ENGL530537`) vào `rule_engine.py`; bổ sung luật chuyển HITL `[R34]` cho đủ **8/8 biểu mẫu có in ô SĐT (`T01, T03, T04, T05, T06, T07, T08, T09`)** (chặn ca `BTEST_011`; không ép SĐT trên `T02` vì phôi `T02` không in ô SĐT) và `[R4C]` (thiếu điểm/mã môn trên đơn chuyển điểm `T04`/`T07`, chặn ca `BTEST_021 simscan`), cùng cờ nguồn dữ liệu **`[R4D]`** (khi mã học phần không đọc trực tiếp từ bbox OCR mà suy luận tạm từ Tên học phần qua Knowledge Base, hệ thống gắn nhãn `[Suy luận từ KB — cần xác nhận mã trên giấy]` và phát `WARNING` chuyển HITL thay vì duyệt `VALID` im lặng); sửa tách cột dọc bảng `T07` đọc đủ `5/5` điểm `10` (`BTEST_019`/`021` chuẩn đạt `VALID 100%`); đổi thông điệp sang *đề xuất tiếp nhận (cán bộ xác nhận cuối)*, bổ sung cảnh báo nhắc bật Auto-Scanner khi nạp ảnh chụp camera, sửa nhãn `Nơi cấp chứng chỉ` (`T07`), chuẩn hóa `&` tên khoa, nhãn Confidence và phiên bản ONNX/PyTorch động; vượt qua **60/60** unit test gốc (`FAR = 0.00%`) + **17/17** unit test luật hậu kiểm (`pipeline/evaluation/test_post_audit_rules.py`). *(Ghi chú thêm về script chấm mù `run_frozen_blind_test_v2.py`: trên đơn `T04`/`T05` có 2 cột mã môn giống nhau nên manifest đếm lặp mỗi mã 2–4 lần khiến tỷ lệ mã học phần `71%` trong CSV mù là mức bảo thủ thấp hơn thực tế.)*

### 3. An toàn Rule Engine (60 ca biên) & Thực nghiệm HITL đối chứng chéo 90 lượt (RQ4)

- **Kiểm thử đơn vị Rule Engine (`pipeline/evaluation/test_rule_engine_boundary.py`):** Khớp kỳ vọng **60 / 60 (100.00%)**, **FAR = 0.00% (0/42)**, **FRR = 0.00% (0/18)**, kích hoạt cờ HITL đúng **42 / 42** ca bất thường.
- **Thực nghiệm bấm giờ HITL 90 lượt thực tế (`hitl_raw_timing_logs.csv`, `N = 3` người tham gia, 45 `MANUAL` + 45 `AI_HITL`, 0 vi phạm Memory Bias):**
  - **Công sức thao tác thực tế của người (`Review + Edit + Confirm`):** Giảm **66.11%** theo trung vị (`105.50s → 35.75s`) và **61.91%** theo trung bình (`102.92s → 39.20s`).
  - **Tổng thời gian gồm cả chờ AI đồng bộ:** Giảm **13.42%** theo trung vị (`105.71s → 91.52s`, do thời gian chờ AI chạy đồng bộ chiếm trung bình `58.5s`/hồ sơ → có thể triệt tiêu bằng hàng đợi chạy nền bất đồng bộ).
  - **Mức tự động hóa cấp trường:** **98.21%** (`1.368 / 1.393` ô không cần sửa), trung bình chỉ **0.56 ô cần sửa/hồ sơ**, **68.89%** hồ sơ Zero-edit (`31 / 45`).
  - **An toàn phát hiện vi phạm:** `AI_HITL` chặn **3 / 3** lượt vi phạm thật (`FTEST_012`, `FTEST_021`, **FAR = 0.00%**), trong khi quy trình nhập tay `MANUAL` để lọt lỗi MSSV 7 chữ số trên `FTEST_021` ở **2 / 2** lượt đo.

### 4. Tối ưu hóa ONNX Runtime & Độ trễ End-to-End (RQ5)

- **Tầng YOLOv11n (`yolo_pytorch_vs_onnx_benchmark.csv`, 50 lần đo):** ONNX Runtime tăng tốc **1.22×** ở `1280px` CPU (`255.22 ms → 208.97 ms`), **2.47×** ở `640px` CPU (`106.83 ms → 43.24 ms`, `23.1 FPS`) và đạt **93.7 FPS** (`1.81×`) ở `640px` GPU.
- **Độ trung thực PyTorch ↔ ONNX (`pytorch_vs_onnx_fidelity_check.csv`):** Khớp **100.0%** hộp biên (`98/98`, Mean IoU = `1.000`, `Max Conf Diff ≤ 3×10⁻⁶`), phán quyết trùng khớp **100%**.
- **Độ trễ toàn quy trình End-to-End (`end_to_end_latency_hardware_benchmark.csv`, `imgsz=1280`):** `8.06–15.67 giây` trên GPU RTX 3050 Ti và `28.77–80.20 giây` trên CPU Intel Core i5-12500H (phụ thuộc số dòng OCR trong bảng điểm).

---

## Cấu trúc thư mục chính

```text
HCMUTE_DocAI_Demo_Package/
├── app.py                                      # Ứng dụng Web Streamlit chính (4 tab, cổng 8501)
├── hitl_timer_app.py                           # Công cụ bấm giờ & ghi log HITL 5 giai đoạn (cổng 8502)
├── run_app.bat                                 # Khởi chạy 1-click Web App trên Windows
├── run_hitl_timer.bat                          # Khởi chạy 1-click công cụ bấm giờ HITL
├── requirements.txt                            # Danh sách thư viện phụ thuộc (Python 3.10/3.11)
├── HUONG_DAN_CAI_DAT.md                        # Hướng dẫn cài đặt & sử dụng chi tiết
├── Ban_Thao_Tieu_Luan_Chuyen_Nganh_AI_HCMUTE.docx  # Bản thảo báo cáo tiểu luận hoàn chỉnh (Tuần 8)
├── Slide_Bao_Ve_TLCN_Hoi_Dong.pptx             # Bộ 19 slide bảo vệ trước Hội đồng (kèm 90 lượt HITL thật & Slide 16 hậu kiểm v2.7)
├── Kich_Ban_Bao_Ve_TLCN_Hoi_Dong.docx          # Kịch bản thuyết trình 15 phút (đủ 19 slide) & 13 câu hỏi phản biện
├── Bao_Cao_Tien_Do_Tuan_*.xlsx                 # Báo cáo tiến độ hàng tuần (Tuần 5–8)
├── pipeline/                                   # Mã nguồn phân tầng sạch theo 4 phân hệ (26 mô-đun)
│   ├── core/                                   # 7 mô-đun lõi vận hành hệ thống
│   │   ├── ontology.py                         # Định nghĩa 18 lớp bố cục & màu sắc
│   │   ├── document_scanner.py                 # Tiền xử lý nắn phẳng phối cảnh & Magic Color
│   │   ├── inference_engine.py                 # Pipeline YOLOv11n + VietOCR + căn cột bảng điểm cv2
│   │   ├── rule_engine.py                      # Động cơ quy chế học vụ HCMUTE (R1x–R5x, T01–T10)
│   │   ├── curriculum_data.py                  # Danh mục chương trình đào tạo HCMUTE
│   │   ├── mock_data.py                        # Kho học phần & dữ liệu chuẩn hóa
│   │   └── hitl_fair_protocol.py               # Giao thức lập lịch & phân tích HITL 90 lượt
│   ├── training/                               # 4 script chuẩn bị dữ liệu & huấn luyện học sâu
│   │   ├── prepare_domain_adaptation_dataset.py
│   │   ├── train_yolov11_domain_adaptation.py
│   │   ├── generate_crop_ocr_dataset.py
│   │   └── train_vietocr_finetune.py
│   ├── evaluation/                             # 7 script unit test, blind test & benchmark RQ3–RQ5
│   │   ├── test_rule_engine_boundary.py        # Bộ kiểm thử đơn vị 60 ca biên độc lập
│   │   ├── test_post_audit_rules.py            # Bộ kiểm thử 17 ca luật hậu kiểm v2.7 (R34, R4C, R4D)
│   │   ├── verify_sig_stamp_pos_neg.py         # Kiểm chứng Pos+Neg không vòng tròn cho chữ ký & mộc
│   │   ├── run_frozen_blind_test_v2.py         # Đánh giá Strictly Blind Hold-Out v2 (BTEST)
│   │   ├── evaluate_final_blind_test.py        # Đánh giá bộ 30 hồ sơ FTEST trên 3 tầng
│   │   ├── benchmark_yolo_onnx.py              # Benchmark PyTorch vs ONNX Runtime
│   │   └── benchmark_end_to_end_system.py      # Benchmark độ trễ toàn trình CPU/GPU
│   └── data_gen/                               # 8 tiện ích sinh biểu mẫu & mô phỏng quét
│       ├── docx_filler.py, pdf_converter.py, stamp_generator.py, transcript_generator.py
│       └── yolo_extractor.py, scan_simulator.py, generate_print_dataset_100.py, generate_final_blind_test_30.py
├── HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2/  # Trọng số YOLO (.pt/.onnx), CSV thực nghiệm & biểu đồ
├── HCMUTE_VietOCR_Finetuned_Artifacts/         # Trọng số VietOCR fine-tuned (.pth) & kết quả RQ1
├── demo_samples/                               # 7 tệp mẫu Live Demo Hội đồng (BTEST_002/020/025/028, FTEST_021, transcript_sample_046)
├── final_blind_test_30_frozen_v2/clean_scans/  # 30 hồ sơ kiểm thử mù BTEST_001–030 (đủ 10 nhóm T01–T10)
├── final_blind_test_30/clean_scans/            # 30 hồ sơ sạch FTEST_001–030 (phục vụ app.py & hitl_timer_app.py)
├── dataset_yolo_transcripts/images/test/       # 5 ảnh bảng điểm cổng đào tạo (gồm transcript_sample_046.png)
├── sample/                                     # Biểu mẫu DOCX gốc (10 loại) & ảnh mẫu thực tế
├── dataset_yolo_domain_adaptation/             # 17 ảnh camera kiểm thử độc lập
└── train_*_kaggle.ipynb                        # 3 notebook huấn luyện học sâu trên Kaggle GPU
```

> **Dataset ảnh đầy đủ trên Kaggle:** https://www.kaggle.com/datasets/nguyenbachtung/database-hcmute

---

## Cài đặt và khởi chạy nhanh

Xem hướng dẫn chi tiết từng bước tại **[HUONG_DAN_CAI_DAT.md](HUONG_DAN_CAI_DAT.md)**.

### Bước 0: Tải trọng số mô hình & ảnh mẫu Demo (bắt buộc khi clone từ GitHub)
Do trọng số VietOCR (`~145 MB`) vượt giới hạn 100 MB của Git, bộ trọng số học sâu (`.pt`, `.onnx`, `.pth`), 7 ảnh mẫu Demo và số liệu/biểu đồ thực nghiệm cho Tab 4 được phát hành tại **GitHub Releases**:
1. Truy cập https://github.com/23110166-tung/TLCN-HKI-2026-2027/releases và tải tệp **`HCMUTE_DocAI_Weights_And_Demo_v2.7.zip`**.
2. Giải nén trực tiếp vào thư mục gốc của dự án (ngang hàng với `app.py`).

### Khởi chạy 1-click trên Windows
- Ứng dụng thẩm định hồ sơ chính (`http://localhost:8501`): nhấp đúp **`run_app.bat`**
- Công cụ bấm giờ thực nghiệm HITL (`http://localhost:8502`): nhấp đúp **`run_hitl_timer.bat`**

### Khởi chạy thủ công qua dòng lệnh
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

---

## Tiến độ hoàn thiện (Tuần 1 – Tuần 8)

- [x] **Tuần 1–2:** Xây dựng ontology 18 lớp, sinh bộ dữ liệu 10 biểu mẫu `T01`–`T10`, ẩn danh PII và công bố Kaggle.
- [x] **Tuần 3–4:** Huấn luyện YOLOv11n/YOLOv8n, thích nghi miền Domain Adaptation (`mAP@0.5: 10.53% → 34.72%`), fine-tune VietOCR (`Exact Match: 51.67% → 69.78%`).
- [x] **Tuần 5–6:** Hoàn thiện Academic Rule Engine (`60/60` ca biên, `FAR 0%`), xuất ONNX Runtime (`100%` độ trung thực), đo benchmark End-to-End CPU/GPU và dựng Web App Streamlit.
- [x] **Tuần 7:** Nâng cấp thuật toán căn cột bảng điểm OpenCV (`_detect_transcript_vertical_gridlines`), đóng băng mã nguồn chạy kiểm thử mù 3 tầng (`BTEST_001`–`030` và `FTEST_001`–`030`), xuất bộ slide và kịch bản bảo vệ Hội đồng.
- [x] **Tuần 8:** Hoàn tất thực nghiệm bấm giờ HITL đối chứng chéo **90 lượt thực tế** (`N = 3`), cập nhật toàn bộ bản thảo tiểu luận Word, tài liệu hướng dẫn và gói nộp `HCMUTE_DocAI_Demo_Package.zip`.
