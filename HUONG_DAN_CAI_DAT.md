# HƯỚNG DẪN CÀI ĐẶT VÀ KHỞI CHẠY HỆ THỐNG HCMUTE DOCAI

Tài liệu này hướng dẫn chi tiết cách cài đặt, khởi chạy và kiểm thử hệ thống **HCMUTE DocAI** (Tiểu luận chuyên ngành AI — HKI 2026–2027) trên máy tính mới một cách nhanh chóng và độc lập cục bộ (không cần kết nối mạng khi suy luận).

---

## 1. Yêu cầu hệ thống và phần cứng

- **Hệ điều hành:** Windows 10/11 (khuyến nghị 64-bit), Ubuntu Linux hoặc macOS.
- **Python:** Phiên bản **`Python 3.10`** hoặc **`Python 3.11`** *(khi cài đặt trên Windows, nhớ tích chọn `"Add Python to PATH"`)*.
- **Phần cứng:**
  - **CPU:** Mọi máy tính văn phòng phổ thông (Intel Core i3/i5/i7, AMD Ryzen). Nhờ **ONNX Runtime**, riêng tầng YOLOv11n chạy nhanh hơn `1.22×` (`1280px`) đến `2.47×` (`640px`) trên CPU; thời gian xử lý toàn quy trình End-to-End (gồm tiền xử lý + YOLO + VietOCR nhiều dòng + Rule Engine) trung bình `28–80 giây/hồ sơ` tùy số dòng môn học.
  - **RAM:** Tối thiểu 8 GB RAM (khuyến nghị 16 GB).
  - **GPU (khuyến nghị để demo nhanh):** Card đồ họa NVIDIA hỗ trợ CUDA (ví dụ RTX 3050 Ti trở lên) giúp rút ngắn độ trễ toàn quy trình xuống còn **`8–16 giây/hồ sơ`**.

---

## 2. Cách khởi chạy (chọn 1 trong 2 cách)

### Cách 1: Khởi chạy 1-click trên Windows (khuyên dùng)
Sau khi giải nén gói `HCMUTE_DocAI_Demo_Package.zip`:

1. Mở thư mục `HCMUTE_DocAI_Demo_Package/`.
2. Nhấp đúp chuột vào **`run_app.bat`** để mở ứng dụng Web thẩm định chính (`http://localhost:8501`).
   - Lần chạy đầu tiên, script tự động tạo môi trường ảo `venv`, cài đặt các thư viện trong `requirements.txt` và mở trình duyệt web.
3. *(Tùy chọn)* Nhấp đúp vào **`run_hitl_timer.bat`** nếu muốn khởi chạy công cụ bấm giờ & ghi log thực nghiệm HITL 5 giai đoạn (`http://localhost:8502`).

### Cách 2: Cài đặt thủ công qua dòng lệnh

```bash
# Bước 1: Di chuyển vào thư mục dự án
cd path/to/HCMUTE_DocAI_Demo_Package

# Bước 2: Tạo và kích hoạt môi trường ảo
python -m venv venv
venv\Scripts\activate
# (Linux/macOS: source venv/bin/activate)

# Bước 3: Cài đặt thư viện
python -m pip install --upgrade pip
pip install -r requirements.txt

# (Nếu máy có GPU NVIDIA CUDA 12.1 và muốn chạy tăng tốc GPU)
# pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# Bước 4: Khởi chạy ứng dụng Web chính
streamlit run app.py --server.port=8501
```

### Tải & kiểm tra cấu trúc trọng số mô hình bắt buộc
Vì trọng số học sâu (`vietocr_hcmute_finetuned.pth` ~145 MB) vượt giới hạn tệp 100 MB của Git và 25 MB đính kèm Email, **nếu bạn tải mã nguồn từ GitHub hoặc bản nén source nhẹ qua Email**, hãy thực hiện thêm 2 bước sau trước khi bấm `run_app.bat`:

1. Tải gói **`HCMUTE_DocAI_Weights_And_Demo_v2.7.zip`** tại mục **GitHub Releases**:  
   👉 https://github.com/23110166-tung/TLCN-HKI-2026-2027/releases
2. Giải nén **trực tiếp vào thư mục gốc chứa `app.py`** (giữ nguyên cấu trúc thư mục bên trong tệp nén — không lồng thêm thư mục phụ).

*(Nếu bạn dùng gói đầy đủ `HCMUTE_DocAI_Demo_Package.zip`, các tệp trọng số dưới đây đã được đóng gói sẵn.)*

Đảm bảo thư mục cài đặt có đủ các tệp trọng số sau:

```text
HCMUTE_DocAI_Demo_Package/
├── HCMUTE_VietOCR_Finetuned_Artifacts/
│   └── vietocr_hcmute_finetuned.pth          (~145 MB)
├── HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2/
│   ├── yolo11_domain_adapted_best.pt         (~5.3 MB)
│   ├── yolo11_domain_adapted_best.onnx       (~10.0 MB)
│   └── *.csv, *.png                          (Số liệu & biểu đồ thực nghiệm)
├── demo_samples/                             (7 tệp mẫu Live Demo Hội đồng sẵn sàng 1-click)
├── final_blind_test_30_frozen_v2/clean_scans/(30 hồ sơ mù BTEST_001–030 đủ T01–T10)
├── final_blind_test_30/clean_scans/          (30 hồ sơ FTEST_001–030 cho app & HITL timer)
├── dataset_yolo_transcripts/images/test/     (5 bảng điểm cổng đào tạo gồm transcript_sample_046.png)
├── sample/                                   (Biểu mẫu DOCX gốc & ảnh mẫu)
├── dataset_yolo_domain_adaptation/           (17 ảnh camera kiểm thử độc lập)
├── pipeline/                                 (Mã nguồn phân tầng: core/, training/, evaluation/, data_gen/)
├── app.py
├── hitl_timer_app.py
├── requirements.txt
├── run_app.bat
└── run_hitl_timer.bat
```

---

## 3. Hướng dẫn kiểm thử nhanh các chức năng chính

1. **Khuyến nghị chất lượng đầu vào chuẩn (Deployment Scope):**
   - Với **đơn học vụ giấy (`T01`–`T09`)**: khuyến nghị quét bằng máy scan văn phòng hoặc ứng dụng **CamScanner / Adobe Scan** trước khi tải lên.
   - Với **bảng điểm học tập (`T10`)**: khuyến nghị nộp trực tiếp tệp PDF hoặc ảnh chụp xuất từ cổng thông tin đào tạo sinh viên.
2. **Thử nghiệm trên giao diện Web (`app.py`, cổng `8501`):**
   - **Sidebar:** Chọn ảnh mẫu có sẵn (ví dụ `REAL_005_IMG_2535.jpg`, `REAL_009_IMG_2539.jpg`, `NguyenBachTung_Academic_Transcript.jpg`) hoặc tải lên tệp ảnh/PDF từ máy tính.
   - **Tùy chọn suy luận:** Bật/tắt **ONNX Runtime (`.onnx`)** và **Auto Document Scanner** (khuyên bật khi đầu vào là ảnh chụp điện thoại bị nghiêng hoặc có bóng đổ).
   - **Tab 1 & Tab 2 (Thẩm định & Hậu kiểm HITL):** Nhấn chạy phân tích để xem khung phát hiện bố cục, dấu hiệu chữ ký/mộc đỏ, bảng học phần và phán quyết `VALID / WARNING / INVALID`. Khi chỉnh sửa trực tiếp bất kỳ ô dữ liệu nào trên bảng HITL, **Academic Rule Engine** lập tức tái thẩm định theo thời gian thực.
   - **Tab 3 (Tra cứu CTĐT & Quy chế):** Xem danh mục mã học phần và 5 nhóm luật thẩm định (`R1x`–`R5x`), bao gồm nguyên tắc xử lý tên trường lịch sử theo mốc `01/01/2026`.
   - **Tab 4 (Báo cáo thực nghiệm):** Xem trực quan các bảng số liệu đã kiểm chứng (RQ1–RQ5, kiểm thử mù 3 tầng, benchmark ONNX/End-to-End và kết quả thực nghiệm HITL).
3. **Chạy kiểm thử tự động bộ 60 ca biên Rule Engine & 14 ca luật hậu kiểm (không cần GPU):**
   ```bash
   python pipeline/evaluation/test_rule_engine_boundary.py
   python pipeline/evaluation/test_post_audit_rules.py
   ```
   Kết quả kỳ vọng: `60/60 (100.00%)`, `FAR = 0.00%`, `FRR = 0.00%` và `14/14 PASS`.

---

## 4. Xử lý sự cố thường gặp (Troubleshooting)

- **Lỗi `Port 8501 is already in use`:** Chạy với cổng khác: `streamlit run app.py --server.port=8503`.
- **Lỗi `AttributeError: module 'numpy' has no attribute ...`:** Do xung đột NumPy 2.x với PyTorch/VietOCR. Khắc phục: `pip install "numpy<2.0.0"`.
- **Máy không có GPU NVIDIA:** Chuyển mục **Thiết bị** trên Sidebar sang `cpu` và bật **ONNX Runtime (`.onnx`)**. Hệ thống vẫn giữ độ trung thực hộp biên `100.0%` (`Mean IoU = 1.000`) và cho kết quả phán quyết đồng nhất hoàn toàn với PyTorch.
- **Cảnh báo trên ảnh chụp quá tối / mất góc:** Quét lại trang đơn bằng ứng dụng CamScanner ở chế độ `Magic Color` hoặc bật tùy chọn **Auto Document Scanner** trên thanh bên trước khi phân tích.
