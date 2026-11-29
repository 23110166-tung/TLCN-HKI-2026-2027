# -*- coding: utf-8 -*-
"""
Export Báo cáo tiến độ Tuần 7 - Tiểu luận CNTT to Excel (.xlsx)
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
import shutil
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_EXCEL = os.path.join(BASE_DIR, "Bao_Cao_Tien_Do_Tuan_7_TLCN.xlsx")
DEMO_EXCEL = os.path.join(BASE_DIR, "HCMUTE_DocAI_Demo_Package", "Bao_Cao_Tien_Do_Tuan_7_TLCN.xlsx")


def create_progress_report_excel(output_path=OUTPUT_EXCEL):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tuần 7"

    ws.views.sheetView[0].showGridLines = True

    NAVY_TITLE = "1B365D"
    SECTION_FILL = "2E4A7D"
    HEADER_FILL = "203764"
    WHITE = "FFFFFF"
    BORDER_COLOR = "BFBFBF"

    font_title = Font(name="Calibri", size=15, bold=True, color=NAVY_TITLE)
    font_section = Font(name="Calibri", size=11, bold=True, color=WHITE)
    font_tbl_header = Font(name="Calibri", size=10, bold=True, color=WHITE)
    font_bold = Font(name="Calibri", size=10, bold=True)
    font_regular = Font(name="Calibri", size=10)

    fill_section = PatternFill(start_color=SECTION_FILL, end_color=SECTION_FILL, fill_type="solid")
    fill_tbl_header = PatternFill(start_color=HEADER_FILL, end_color=HEADER_FILL, fill_type="solid")

    thin_border = Border(
        left=Side(style="thin", color=BORDER_COLOR),
        right=Side(style="thin", color=BORDER_COLOR),
        top=Side(style="thin", color=BORDER_COLOR),
        bottom=Side(style="thin", color=BORDER_COLOR),
    )

    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_top_left = Alignment(horizontal="left", vertical="top", wrap_text=True)
    align_top_center = Alignment(horizontal="center", vertical="top", wrap_text=True)

    # 1. Tiêu đề báo cáo (Dòng 1)
    ws.merge_cells("A1:H1")
    cell_a1 = ws["A1"]
    cell_a1.value = "Báo cáo tiến độ Tuần 7 - Tiểu luận CNTT"
    cell_a1.font = font_title
    cell_a1.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 32
    ws.row_dimensions[2].height = 10

    # 2. Thông tin chung (Dòng 3-7)
    ws.merge_cells("A3:H3")
    sec1 = ws["A3"]
    sec1.value = " Thông tin chung"
    sec1.font = font_section
    sec1.fill = fill_section
    sec1.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[3].height = 22

    info_data = [
        (4, "Tên đề tài:", "Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ của thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu"),
        (5, "Giảng viên HD:", "TS. Bùi Mạnh Quân"),
        (6, "Sinh viên TH:", "Nguyễn Bách Tùng (23110166), Nguyễn Hưng Nguyên (23110035), Trần Cẩm Long (23110122)"),
        (7, "Thời gian:", "Tuần 7"),
    ]
    for r_idx, label, val in info_data:
        ws.cell(row=r_idx, column=1, value=label).font = font_bold
        ws.cell(row=r_idx, column=1).alignment = Alignment(horizontal="left", vertical="center")
        ws.merge_cells(start_row=r_idx, start_column=2, end_row=r_idx, end_column=8)
        val_cell = ws.cell(row=r_idx, column=2, value=val)
        val_cell.font = font_regular
        val_cell.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[r_idx].height = 19
    ws.row_dimensions[8].height = 10

    # 3. Mục tiêu & kế hoạch Tuần 7 (Dòng 9-14)
    ws.merge_cells("A9:H9")
    sec2 = ws["A9"]
    sec2.value = " Mục tiêu & kế hoạch Tuần 7"
    sec2.font = font_section
    sec2.fill = fill_section
    sec2.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[9].height = 22

    objectives = [
        "Đóng băng 100% mã nguồn pipeline và chạy kiểm thử mù độc lập đúng 1 lần duy nhất trên bộ 30 hồ sơ mới hoàn toàn (BTEST_001–BTEST_030, seed 20261123, 0% trùng lặp với tập huấn luyện và tập thực địa) ở 2 chế độ tài liệu số (frozen_clean) và mô phỏng nhiễu quét (frozen_simscan).",
        "Nâng cấp tầng tiền xử lý tài liệu kiểu CamScanner (pipeline/document_scanner.py: tự động hiệu chỉnh xoay EXIF, cắt khung giấy 4 góc, nắn phẳng phối cảnh, tẩy bóng đổ) kết hợp nhận diện mộc tròn hình học và căn cột bảng điểm tự động bằng đường kẻ dọc OpenCV (cv2 Sobel X + MORPH_OPEN).",
        "Thu thập và chạy khảo sát giới hạn đầu vào (stress-test khoảng cách miền) trên 30 hồ sơ giấy chụp camera cầm tay (FTEST_001–FTEST_030, đủ 10 nhóm biểu mẫu T01–T10, chuẩn hóa font tên trường theo mốc 01/01/2026 và vị trí chữ ký/mộc đỏ) nhằm làm cơ sở đề xuất quy chuẩn quét đầu vào.",
        "Tái xác minh bộ 60 ca kiểm thử biên độc lập của Rule Engine (FAR = 0.00%) và đồng bộ toàn bộ mã nguồn cùng 9 bảng kết quả CSV sang gói triển khai HCMUTE_DocAI_Demo_Package.",
        "Hoàn thiện lịch và biểu mẫu đối chứng chéo bấm giờ HITL công bằng (hitl_trial_schedule.csv, 90 lượt đo cho N = 3 người tham gia độc lập) để triển khai đo thực tế ở Tuần 8.",
    ]
    for idx, text in enumerate(objectives, start=10):
        ws.cell(row=idx, column=1, value=idx - 9).alignment = align_top_center
        ws.cell(row=idx, column=1).font = font_regular
        ws.cell(row=idx, column=1).border = thin_border
        ws.merge_cells(start_row=idx, start_column=2, end_row=idx, end_column=8)
        c = ws.cell(row=idx, column=2, value=text)
        c.font = font_regular
        c.alignment = align_top_left
        for col_i in range(2, 9):
            ws.cell(row=idx, column=col_i).border = thin_border
        ws.row_dimensions[idx].height = 32
    ws.row_dimensions[15].height = 10

    # 4. Phân công chi tiết công việc Tuần 7 (Dòng 16-22)
    ws.merge_cells("A16:H16")
    sec3 = ws["A16"]
    sec3.value = " Phân công chi tiết công việc Tuần 7"
    sec3.font = font_section
    sec3.fill = fill_section
    sec3.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[16].height = 22

    headers_t7 = ["STT", "Hạng mục / module", "Đầu việc chi tiết", "Người phụ trách", "Dự kiến", "Trạng thái", "Kết quả / deliverables", "Ghi chú"]
    for col_idx, h_name in enumerate(headers_t7, start=1):
        cell = ws.cell(row=17, column=col_idx, value=h_name)
        cell.font = font_tbl_header
        cell.fill = fill_tbl_header
        cell.alignment = align_center
        cell.border = thin_border
    ws.row_dimensions[17].height = 26

    tasks_data = [
        (
            1,
            "Đóng băng pipeline & kiểm thử mù 1 lần duy nhất (BTEST_001–BTEST_030)",
            "Đóng băng toàn bộ mã nguồn pipeline (inference_engine.py, document_scanner.py, rule_engine.py); xây dựng pipeline/run_frozen_blind_test_v2.py sinh 30 hồ sơ mới hoàn toàn (seed 20261123, loại trừ 100% 140 MSSV, 128 họ tên, 117 SĐT của tập cũ và tập thực địa); chạy đánh giá đúng 1 lần duy nhất trên cả 2 biến thể frozen_clean (tài liệu số) và frozen_simscan (mô phỏng nhiễu quét).",
            "Nguyễn Bách Tùng,\nNguyễn Hưng Nguyên",
            "Tuần 7",
            "Đã hoàn thành",
            "Xuất 6 bảng CSV độc lập (final_blind_test_frozen_clean_*.csv và frozen_simscan_*.csv):\n- Chế độ frozen_clean (N = 30): thẩm định trước HITL đạt 20/30 (66.67%), chính xác cấp trường 529/704 (75.14%), MSSV 25/30 (83.33%), họ tên 25/30 (83.33%), SĐT 23/27 (85.19%), mã môn 143/201 (71.14%), điểm 112/161 (69.57%), tín chỉ 147/201 (73.13%), chữ ký 27/27 (100%), mộc đỏ 27/27 (100%), FAR 1/2 (50%), FRR 9/28 (32.14%).\n- Chế độ frozen_simscan (N = 30): thẩm định trước HITL đạt 18/30 (60.00%), chính xác cấp trường 520/704 (73.86%), MSSV 27/30 (90.00%), chữ ký 27/27 (100%), mộc đỏ 27/27 (100%), FAR 1/2 (50%), FRR 11/28 (39.29%).",
            "Không chỉnh sửa ngược mã nguồn sau khi mở kết quả để bảo toàn chuẩn mực kiểm thử mù độc lập.",
        ),
        (
            2,
            "Tích hợp tiền xử lý kiểu CamScanner & căn cột bảng điểm tự động (cv2)",
            "Nâng cấp pipeline/document_scanner.py (tự động xoay EXIF, cắt 4 góc khung giấy, nắn phẳng phối cảnh, tẩy bóng đổ, cân bằng tương phản Magic Color); bổ sung phát hiện mộc tròn hình học và phương thức _detect_transcript_vertical_gridlines (Sobel X + mở hình thái dọc khớp 11 vạch chia 10 cột) trong pipeline/inference_engine.py.",
            "Nguyễn Bách Tùng",
            "Tuần 7",
            "Đã hoàn thành",
            "Kiểm chứng trên 3 bảng điểm giấy đã qua scanner từng trang (FTEST_028–030): hết lỗi lệch cột tín chỉ sang điểm hệ 10; khớp mã môn đạt 20/24, 29/30, 34/35; khớp điểm số đạt 19/20 (95.0%), 25/26 (96.2%), 28/33 (84.8%).\nKhông suy giảm trên ảnh chuẩn cổng đào tạo (transcript_sample_046.png: 35 môn VALID; NguyenBachTung_Academic_Transcript.jpg: 56 môn).",
            "Khắc phục hiện tượng lệch cột giữa bản in A4 (tên môn xuống nhiều dòng) và ảnh màn hình máy tính.",
        ),
        (
            3,
            "Khảo sát giới hạn đầu vào trên 30 ảnh chụp camera cầm tay (stress-test)",
            "Sửa lỗi font/ngắt dòng tên trường mới (mốc 01/01/2026) và neo tọa độ chữ ký/mộc đỏ theo văn bản PDF; in và chụp camera điện thoại cầm tay 30 hồ sơ (FTEST_001–FTEST_030, gồm 3 bảng điểm đa trang IMG_3015–IMG_3024); chạy đánh giá đối chứng qua pipeline/evaluate_final_blind_test.py (--mode real --use-scanner) để đo khoảng cách miền thực địa.",
            "Nguyễn Hưng Nguyên,\nTrần Cẩm Long",
            "Tuần 7",
            "Đã hoàn thành",
            "Xuất 3 bảng CSV thực địa (final_blind_test_real_scanned_*.csv):\n- Thẩm định trước HITL tăng từ 2/30 (camera thô) lên 8/30 (26.67%), FAR = 0/2 (0.00%).\n- Chính xác cấp trường: 376/721 (52.15%), gồm MSSV 22/30 (73.33%), họ tên 25/30 (83.33%), SĐT 16/27 (59.26%), mã môn 116/210 (55.24%), điểm 47/162 (29.01%), tín chỉ 104/208 (50.00%), chữ ký 19/27 (70.37%), mộc đỏ 27/27 (100.00%).",
            "Ghi nhận trung thực vai trò là tập khảo sát lỗi thực địa (stress-test khoảng cách miền), làm căn cứ khuyến nghị quy chuẩn quét đầu vào.",
        ),
        (
            4,
            "Tái xác minh Rule Engine 60 ca biên & đồng bộ gói triển khai demo",
            "Chạy lại bộ kiểm thử đơn vị biên độc lập (pipeline/test_rule_engine_boundary.py) sau các cập nhật tiền xử lý; kiểm tra biên dịch toàn bộ module và đồng bộ mã nguồn cùng 9 bảng CSV thực nghiệm sang HCMUTE_DocAI_Demo_Package.",
            "Nguyễn Bách Tùng",
            "Tuần 7",
            "Đã hoàn thành",
            "Rule Engine đạt 60/60 ca biên (100.00%): FAR = 0.00% (0/42 ca vi phạm bị lọt), FRR = 0.00% (0/18 ca chuẩn bị bác bỏ oan), tỷ lệ chuyển HITL = 42/60 (70.0%).\nĐồng bộ hoàn tất mã nguồn pipeline và thư mục Artifacts v2 sang HCMUTE_DocAI_Demo_Package.",
            "Bảo đảm không phát sinh hồi quy ở tầng quy chế nghiệp vụ.",
        ),
        (
            5,
            "Hoàn thiện lịch & biểu mẫu thực nghiệm bấm giờ HITL công bằng",
            "Thiết lập ma trận phân công đối chứng chéo hitl_trial_schedule.csv gồm 90 lượt đo cho N = 3 người tham gia độc lập (P01–P03), tách 2 tập SET_A / SET_B và đảo thứ tự MANUAL vs AI_HITL chống hiệu ứng học thuộc; chuẩn bị hướng dẫn thao tác để tổ chức bấm giờ thu log thô.",
            "Trần Cẩm Long",
            "Tuần 7 - Tuần 8",
            "Đang thực hiện",
            "Hoàn tất file hitl_trial_schedule.csv (90 lượt phân bổ cân bằng đủ 10 nhóm biểu mẫu T01–T10) và quy trình ghi log thời gian từng thành phần (tải ảnh, AI chạy, rà soát mắt, sửa ô, xác nhận).",
            "Tổ chức chạy bấm giờ thực tế với người tham gia độc lập và tổng hợp log thô ngay đầu Tuần 8.",
        ),
    ]

    for r_idx, row_values in enumerate(tasks_data, start=18):
        for col_idx, val in enumerate(row_values, start=1):
            cell = ws.cell(row=r_idx, column=col_idx, value=val)
            cell.font = font_regular
            cell.border = thin_border
            if col_idx in [1, 4, 5, 6]:
                cell.alignment = align_top_center
            else:
                cell.alignment = align_top_left
            if col_idx == 6:
                cell.font = font_bold
        ws.row_dimensions[r_idx].height = 114 if r_idx == 18 else 96
    ws.row_dimensions[23].height = 10

    # 5. Khó khăn, vướng mắc & giải pháp đề xuất (Dòng 24-27)
    ws.merge_cells("A24:H24")
    sec4 = ws["A24"]
    sec4.value = " Khó khăn, vướng mắc & giải pháp đề xuất"
    sec4.font = font_section
    sec4.fill = fill_section
    sec4.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[24].height = 22

    ws.cell(row=25, column=1, value="STT").alignment = align_center
    ws.cell(row=25, column=2, value="Khó khăn gặp phải").alignment = align_center
    ws.cell(row=25, column=3, value="Hướng giải quyết").alignment = align_center
    ws.cell(row=25, column=4, value="Xin ý kiến GVHD").alignment = align_center
    ws.merge_cells("E25:H25")
    ws.cell(row=25, column=5, value="Ghi chú").alignment = align_center
    for col_i in range(1, 9):
        c = ws.cell(row=25, column=col_i)
        c.font = font_tbl_header
        c.fill = fill_tbl_header
        c.border = thin_border
    ws.row_dimensions[25].height = 26

    issues = [
        (
            1,
            "Trên lần chạy kiểm thử mù độc lập duy nhất (BTEST_001–BTEST_030), phát sinh 1 ca lọt lỗi ở BTEST_011 (T04_CHUYEN_DIEM gài SĐT 8 số '09165421' kỳ vọng WARNING nhưng hệ thống trả VALID, làm FAR = 1/2) do tầng OCR bỏ sót không trích xuất trường SĐT nên luật kiểm tra định dạng SĐT chưa kích hoạt; riêng ca BTEST_020 (MSSV 7 số) vẫn bị chặn chính xác INVALID.",
            "Giữ nguyên kỷ luật không chỉnh sửa code ngược theo tập kiểm thử mù; ghi nhận trung thực nguyên nhân gốc rễ ca BTEST_011 vào phân tích lỗi (phân biệt rõ FAR của riêng Rule Engine đạt 0.00% trên 60 ca biên với FAR đầu-cuối khi OCR bỏ sót trường) và nhấn mạnh vai trò bắt buộc của bước rà soát HITL khi trường liên hệ để trống.",
            "Kính nhờ Thầy xác nhận cách báo cáo tách bạch FAR của tầng Rule Engine độc lập (0.00% trên 60 ca biên) với FAR đầu-cuối trên tập kiểm thử mù để bảo đảm tính khách quan.",
            "Không tinh chỉnh đè lên tập mù nhằm giữ trọn giá trị kiểm chứng độc lập.",
        ),
        (
            2,
            "Khoảng cách miền trên ảnh chụp camera cầm tay còn lớn: ảnh bị bóng đổ, cong giấy và 3 bảng điểm đa trang ghép dọc bị lệch lề trang 2+ cùng tên môn xuống 2–3 dòng khiến tỷ lệ thẩm định tự động trên tập chụp giấy mới đạt 8/30 (26.67%), thấp hơn rõ rệt so với tài liệu số (20/30 = 66.67%) và mô phỏng nhiễu quét nhẹ (18/30 = 60.00%).",
            "Tích hợp sẵn bộ tiền xử lý Auto Document Scanner và căn cột cv2 (bảng điểm giấy quét từng trang đạt 84.8%–96.2% khớp điểm); đồng thời xác định rõ phạm vi triển khai chuẩn: khuyến nghị quét đơn giấy bằng máy scan hoặc app CamScanner, và nộp trực tiếp file PDF/ảnh xuất từ cổng sinh viên đối với bảng điểm (T10), kết hợp hậu kiểm HITL.",
            "Xin Thầy cho ý kiến về cách phân tách minh bạch 3 tầng thực nghiệm trong báo cáo: (1) kiểm thử mù tài liệu số (30 hồ sơ mới), (2) kiểm thử mù mô phỏng nhiễu quét (30 hồ sơ mới), và (3) khảo sát stress-test thực địa (30 ảnh chụp giấy).",
            "Tiết kiệm chi phí in ấn lại mà vẫn bảo đảm tính trung thực khoa học tuyệt đối.",
        ),
    ]

    for r_idx, (stt, prob, sol, ask, note) in enumerate(issues, start=26):
        ws.cell(row=r_idx, column=1, value=stt).alignment = align_top_center
        ws.cell(row=r_idx, column=1).font = font_regular
        ws.cell(row=r_idx, column=1).border = thin_border

        ws.cell(row=r_idx, column=2, value=prob).alignment = align_top_left
        ws.cell(row=r_idx, column=2).font = font_regular
        ws.cell(row=r_idx, column=2).border = thin_border

        ws.cell(row=r_idx, column=3, value=sol).alignment = align_top_left
        ws.cell(row=r_idx, column=3).font = font_regular
        ws.cell(row=r_idx, column=3).border = thin_border

        ws.cell(row=r_idx, column=4, value=ask).alignment = align_top_left
        ws.cell(row=r_idx, column=4).font = font_regular
        ws.cell(row=r_idx, column=4).border = thin_border

        ws.merge_cells(start_row=r_idx, start_column=5, end_row=r_idx, end_column=8)
        nc = ws.cell(row=r_idx, column=5, value=note)
        nc.alignment = align_top_left
        nc.font = font_regular
        for col_i in range(5, 9):
            ws.cell(row=r_idx, column=col_i).border = thin_border
        ws.row_dimensions[r_idx].height = 108
    ws.row_dimensions[28].height = 10

    # 6. Kế hoạch dự kiến Tuần 8 (Dòng 29-33)
    ws.merge_cells("A29:H29")
    sec5 = ws["A29"]
    sec5.value = " Kế hoạch dự kiến Tuần 8"
    sec5.font = font_section
    sec5.fill = fill_section
    sec5.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[29].height = 22

    ws.cell(row=30, column=1, value="STT").alignment = align_center
    ws.cell(row=30, column=2, value="Hạng mục").alignment = align_center
    ws.cell(row=30, column=3, value="Đầu việc chuẩn bị").alignment = align_center
    ws.cell(row=30, column=4, value="Dự kiến").alignment = align_center
    ws.merge_cells("E30:H30")
    ws.cell(row=30, column=5, value="Ghi chú").alignment = align_center
    for col_i in range(1, 9):
        c = ws.cell(row=30, column=col_i)
        c.font = font_tbl_header
        c.fill = fill_tbl_header
        c.border = thin_border
    ws.row_dimensions[30].height = 26

    w8_plans = [
        (
            1,
            "Thực nghiệm bấm giờ HITL công bằng có log thô (N >= 3 người độc lập)",
            "Triển khai chạy thực tế 90 lượt đo theo lịch đối chứng chéo hitl_trial_schedule.csv (MANUAL vs AI_HITL trên SET_A/SET_B) với N >= 3 người tham gia độc lập; ghi nhận log thời gian từng bước (tải ảnh, AI suy luận, rà soát bằng mắt, sửa ô sai, xác nhận) và xuất bảng tổng hợp tiết kiệm thời gian cùng độ chính xác sau HITL thực chứng.",
            "Tuần 8",
            "Hoàn thiện bằng chứng định lượng công thái học - vận hành theo góp ý của GVHD.",
        ),
        (
            2,
            "Đối chứng thực địa bằng app CamScanner trên 30 bản in giấy đã có",
            "Tận dụng chính 30 tờ hồ sơ đã in sẵn (không phát sinh chi phí in mới), quét lại bằng app CamScanner hoặc Adobe Scan trên điện thoại và chạy đánh giá đối chứng 3 mức đầu vào (camera thô, camera qua scanner nội bộ, bản quét CamScanner chuẩn) nhằm minh chứng định lượng khuyến nghị quy trình vận hành thực tế.",
            "Tuần 8",
            "Làm rõ mức cải thiện khi người dùng tuân thủ hướng dẫn quét hồ sơ đầu vào.",
        ),
        (
            3,
            "Cập nhật giao diện web, kiểm thử đa phần cứng & diễn tập demo",
            "Cập nhật hiển thị đồng bộ các bảng số liệu kiểm thử mù mới nhất (frozen_clean, frozen_simscan, real_scanned) và kết quả bấm giờ HITL lên tab 4 của app.py; đo lại độ trễ toàn quy trình trên máy tính văn phòng chỉ dùng CPU qua gói đóng gói 1-click (run_app.bat) và diễn tập kịch bản trình diễn trực tiếp.",
            "Tuần 8",
            "Bảo đảm toàn bộ giao diện, số liệu và gói triển khai đồng nhất trước buổi nghiệm thu.",
        ),
    ]

    for r_idx, (stt, item, prep, due, note) in enumerate(w8_plans, start=31):
        ws.cell(row=r_idx, column=1, value=stt).alignment = align_top_center
        ws.cell(row=r_idx, column=1).font = font_regular
        ws.cell(row=r_idx, column=1).border = thin_border

        ws.cell(row=r_idx, column=2, value=item).alignment = align_top_left
        ws.cell(row=r_idx, column=2).font = font_regular
        ws.cell(row=r_idx, column=2).border = thin_border

        ws.cell(row=r_idx, column=3, value=prep).alignment = align_top_left
        ws.cell(row=r_idx, column=3).font = font_regular
        ws.cell(row=r_idx, column=3).border = thin_border

        ws.cell(row=r_idx, column=4, value=due).alignment = align_top_center
        ws.cell(row=r_idx, column=4).font = font_regular
        ws.cell(row=r_idx, column=4).border = thin_border

        ws.merge_cells(start_row=r_idx, start_column=5, end_row=r_idx, end_column=8)
        note_cell = ws.cell(row=r_idx, column=5, value=note)
        note_cell.alignment = align_top_left
        note_cell.font = font_regular
        for col_i in range(5, 9):
            ws.cell(row=r_idx, column=col_i).border = thin_border
        ws.row_dimensions[r_idx].height = 60

    col_widths = {
        "A": 7.0,
        "B": 26.0,
        "C": 44.0,
        "D": 19.0,
        "E": 13.0,
        "F": 16.0,
        "G": 42.0,
        "H": 26.0,
    }
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    wb.save(output_path)
    if os.path.exists(os.path.dirname(DEMO_EXCEL)):
        shutil.copy2(output_path, DEMO_EXCEL)
    print(f"✅ Đã xuất thành công file Excel Báo cáo tiến độ Tuần 7 tại: {output_path}")
    print(f"✅ Đã đồng bộ sang: {DEMO_EXCEL}")
    return output_path


if __name__ == "__main__":
    create_progress_report_excel()
