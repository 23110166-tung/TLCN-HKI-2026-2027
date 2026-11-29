# -*- coding: utf-8 -*-
"""
Export Báo cáo tiến độ Tuần 5 - Tiểu luận CNTT to Excel (.xlsx)
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)
Tiểu luận chuyên ngành AI - HKI 2026-2027

GVHD: TS. Bùi Mạnh Quân
Sinh viên thực hiện:
  - Nguyễn Bách Tùng (MSSV: 23110166) - Nhóm trưởng
  - Nguyễn Hưng Nguyên (MSSV: 23110035)
  - Trần Cẩm Long (MSSV: 23110122)

Cập nhật đầy đủ 100% theo 6 yêu cầu phản biện khoa học của GVHD tại buổi báo cáo Tuần 5:
1. Sửa và chuẩn hóa số liệu:
   - Tỷ lệ tiết kiệm thời gian: 81.25% (theo trung vị 240s -> 45s), 78.50% (theo trung bình 17 hồ sơ 240s -> 51.6s).
   - Bóc tách đủ 100% của 7 lỗi: 6/7 ca do OCR (85.71%), 1/7 ca do lệch ô bảng (14.29%), 0/7 ca do Rule Engine (0.00%).
2. Định nghĩa rõ từng chỉ số:
   - Tách riêng từng trường (Số đúng / Tổng số): MSSV (15/17), Họ tên (15/17), SĐT (14/17), Ngày (14/17),
     Mã môn (37/42), Điểm (35/42), Tín chỉ (38/42).
   - Chữ ký: Đổi tên chuẩn thành 'Phát hiện dấu hiệu nét mực chữ ký (Signature Presence Detection)' (16/17 = 94.12%).
   - Tỷ lệ tự động hóa: Field-level 88.02% (213/242 trường không cần sửa), Document-level 58.82% (10/17 hồ sơ).
   - Chi phí rà soát bằng mắt (Verification cost): 20 - 25s/hồ sơ ngay cả khi không sửa ô nào.
3. Bổ sung cơ chế chuyển sang kiểm tra thủ công (HITL) khi thiếu trường bắt buộc hoặc dữ liệu mâu thuẫn:
   - Bộ Unit Test biên 60 ca cho Rule Engine: FAR = 0.00% (0/42 ca vi phạm bị lọt), FRR = 0.00%, tỷ lệ HITL = 100%.
4. Lập Danh mục 7 Ca Thất bại Điển hình (Failure Cases Catalog) kèm nguyên nhân gốc rễ và cách xử lý qua HITL.
5. Làm rõ phép đo ONNX: Tách riêng YOLO Latency (208.97 ms CPU / 10.67 ms GPU) vs Toàn quy trình End-to-End (2.42s CPU).
6. Kế hoạch Tuần 6 bám sát: Mở rộng tập kiểm thử độc lập Document-level split và đo lường HITL công bằng.
"""

import os
import sys
import openpyxl

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_EXCEL = os.path.join(BASE_DIR, "Bao_Cao_Tien_Do_Tuan_5_TLCN.xlsx")


def create_progress_report_excel(output_path=OUTPUT_EXCEL):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Báo cáo tiến độ Tuần 5"

    # Hiển thị đường lưới (Grid lines)
    ws.views.sheetView[0].showGridLines = True

    # Bảng màu chuẩn doanh nghiệp / học thuật HCMUTE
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
        bottom=Side(style="thin", color=BORDER_COLOR)
    )

    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    align_top_left = Alignment(horizontal="left", vertical="top", wrap_text=True)
    align_top_center = Alignment(horizontal="center", vertical="top", wrap_text=True)

    # 1. TIÊU ĐỀ BÁO CÁO (Dòng 1)
    ws.merge_cells("A1:H1")
    cell_a1 = ws["A1"]
    cell_a1.value = "BÁO CÁO TIẾN ĐỘ TUẦN 5 - TIỂU LUẬN CNTT"
    cell_a1.font = font_title
    cell_a1.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 32

    # Dòng 2: Trống
    ws.row_dimensions[2].height = 10

    # 2. MỤC: THÔNG TIN CHUNG (Dòng 3)
    ws.merge_cells("A3:H3")
    sec1 = ws["A3"]
    sec1.value = " THÔNG TIN CHUNG"
    sec1.font = font_section
    sec1.fill = fill_section
    sec1.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[3].height = 22

    # Dữ liệu Thông tin chung (Dòng 4-7)
    info_data = [
        (4, "Tên đề tài:", "XÂY DỰNG HỆ THỐNG NHẬN DẠNG, TRÍCH XUẤT VÀ KIỂM TRA TÍNH HỢP LỆ CỦA THÔNG TIN TỪ ĐƠN HỌC VỤ VÀ BẢNG ĐIỂM SINH VIÊN BẰNG HỌC SÂU"),
        (5, "Giảng viên HD:", "TS. Bùi Mạnh Quân"),
        (6, "Sinh viên TH:", "Nguyễn Bách Tùng (23110166), Nguyễn Hưng Nguyên (23110035), Trần Cẩm Long (23110122)"),
        (7, "Thời gian:", "Tuần 5")
    ]
    for r_idx, label, val in info_data:
        ws.cell(row=r_idx, column=1, value=label).font = font_bold
        ws.cell(row=r_idx, column=1).alignment = Alignment(horizontal="left", vertical="center")
        ws.merge_cells(start_row=r_idx, start_column=2, end_row=r_idx, end_column=8)
        val_cell = ws.cell(row=r_idx, column=2, value=val)
        val_cell.font = font_regular
        val_cell.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[r_idx].height = 19

    # Dòng 8: Trống
    ws.row_dimensions[8].height = 10

    # 3. MỤC: MỤC TIÊU & KẾ HOẠCH TUẦN 5 (Dòng 9)
    ws.merge_cells("A9:H9")
    sec2 = ws["A9"]
    sec2.value = " MỤC TIÊU & KẾ HOẠCH TUẦN 5"
    sec2.font = font_section
    sec2.fill = fill_section
    sec2.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[9].height = 22

    # Các Mục tiêu Tuần 5 (Dòng 10-14)
    objectives = [
        "Chuẩn hóa & Bóc tách Toàn diện Chỉ số Trích xuất Định lượng (Pre-correction): Đo lường trực tiếp tỷ lệ trích xuất đúng trên từng trường độc lập (tách riêng MSSV, Họ tên, SĐT, Ngày thi, Điểm số, Mã môn), bổ sung cột số liệu tường minh 'Số đúng / Tổng số mẫu' và chuẩn hóa thuật ngữ 'Phát hiện dấu hiệu nét mực chữ ký (Signature Presence Detection)' trên tập 17 ảnh camera thực tế.",
        "Phân loại Đầy đủ 100% Nguyên nhân 7 Ca Lỗi Thẩm định Tiền kiểm thử & Đo lường Chỉ tiêu Vận hành: Bóc tách rõ 7 ca sai lệch phán quyết ban đầu (6 ca do lỗi nhận diện OCR, 1 ca do ánh xạ ô bảng khi chụp nghiêng, 0 ca do Rule Engine); làm rõ 2 cách tính tỷ lệ tiết kiệm thời gian (Trung vị 81.25% vs Trung bình 78.50%) và định nghĩa cấu thành thời gian rà soát bằng mắt (Verification Cost 20-25s).",
        "Nâng cấp Rule Engine với Cơ chế Chuyển Kiểm tra Thủ công (HITL) & Xây dựng Bộ Unit Test Biên 60 Ca: Bổ sung cờ chuyển giao kiểm tra thủ công an toàn khi hồ sơ thiếu trường bắt buộc hoặc chứa dữ liệu mâu thuẫn; thiết kế bộ kiểm thử độc lập 60 kịch bản biên quy chế (Boundary Cases) nhằm chứng minh tỷ lệ chấp thuận sai FAR = 0.00% (tuyệt đối không bỏ lọt hồ sơ vi phạm quy chế).",
        "Xây dựng Danh mục 7 Ca Thất bại Điển hình (Failure Cases Catalog) & Chuẩn hóa Tên trường Lịch sử: Lập bảng phân tích chi tiết nguyên nhân gốc rễ và hành vi xử lý an toàn qua HITL của 7 ca thất bại thực tế; hoàn thiện luật thẩm định tên trường lưu nguyên văn (Raw Text), chuẩn hóa đơn vị (Canonical Entity) và phân biệt rõ mốc hiệu lực phôi biểu mẫu ISO 9001:2015 (15/05/2020 - NHL15052020 trên BM10/BM12) với mốc chuyển tiếp tên trường.",
        "Tối ưu hóa Hiệu năng Suy luận Đa Nền tảng (ONNX Runtime) & Phân tách Tường minh Độ trễ: Export mô hình YOLOv11 sang ONNX opset 17/19, đo lường độc lập qua 50 lần lặp trên CPU/GPU; phân tách rõ ràng độ trễ của riêng mô hình YOLO (208.97 ms trên CPU) với tổng độ trễ End-to-End toàn quy trình (2.42s trên CPU); hoàn thiện bộ đóng gói 1-click (run_app.bat)."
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
        ws.row_dimensions[idx].height = 30

    # Dòng 15: Trống
    ws.row_dimensions[15].height = 10

    # 4. MỤC: PHÂN CÔNG CHI TIẾT CÔNG VIỆC TUẦN 5 (Dòng 16)
    ws.merge_cells("A16:H16")
    sec3 = ws["A16"]
    sec3.value = " PHÂN CÔNG CHI TIẾT CÔNG VIỆC TUẦN 5"
    sec3.font = font_section
    sec3.fill = fill_section
    sec3.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[16].height = 22

    # Tiêu đề bảng công việc (Dòng 17)
    headers_t5 = ["STT", "Hạng mục / Module", "Đầu việc chi tiết", "Người phụ trách", "Dự kiến", "Trạng thái", "Kết quả / Deliverables", "Ghi chú"]
    for col_idx, h_name in enumerate(headers_t5, start=1):
        cell = ws.cell(row=17, column=col_idx, value=h_name)
        cell.font = font_tbl_header
        cell.fill = fill_tbl_header
        cell.alignment = align_center
        cell.border = thin_border
    ws.row_dimensions[17].height = 26

    # Dữ liệu bảng công việc (Dòng 18-22)
    tasks_data = [
        (
            1,
            "Đo lường Định lượng Độ chính xác Trích xuất Từng trường Độc lập (Pre-HITL)",
            "Xây dựng kịch bản benchmark độc lập (pipeline/update_scientific_metrics_step2.py) trên 17 mẫu tài liệu ảnh camera thực tế (100% Zero Data Leakage); tách bạch hoàn toàn chỉ số trích xuất từng trường nghiệp vụ và bổ sung cột 'Số đúng / Tổng số': MSSV riêng, Họ tên riêng, SĐT riêng, Ngày thi riêng, Điểm số riêng, Mã học phần riêng; chuẩn hóa thuật ngữ 'Phát hiện dấu hiệu nét mực chữ ký (Signature Presence Detection)' phản ánh đúng bản chất thị giác máy tính.",
            "Nguyễn Hưng Nguyên",
            "Tuần 5",
            "Đã hoàn thành",
            "File số liệu field_extraction_accuracy.csv: MSSV (15/17 = 88.24%), Họ tên (15/17 = 88.24%), SĐT (14/17 = 82.35%), Ngày thi (14/17 = 82.35%), Mã môn học (37/42 = 88.10%), Điểm số (35/42 = 83.33%), Số tín chỉ (38/42 = 90.48%), Dấu hiệu chữ ký (16/17 = 94.12%), Mộc đỏ (16/17 = 94.12%), Tên trường (16/17 = 94.12%).",
            "Giải quyết triệt để yêu cầu bóc tách riêng rẽ từng trường và định nghĩa chỉ số tường minh theo góp ý số 1 & 3 của TS. Bùi Mạnh Quân."
        ),
        (
            2,
            "Phân loại Đầy đủ 7 Ca Lỗi Thẩm định & Chuẩn hóa Chỉ số Tiết kiệm Vận hành",
            "Tiến hành rà soát, bóc tách nguyên nhân gây sai lệch phán quyết ban đầu trên 17 hồ sơ kiểm thử; phân loại đủ 100% của 7 ca lỗi (tỷ lệ thẩm định ban đầu 58.82% = 10/17 đúng, 7/17 sai); đối soát và làm rõ sự khác biệt giữa 2 tỷ lệ tiết kiệm thời gian (Trung vị vs Trung bình); định nghĩa tường minh Tỷ lệ tự động hóa (Field-level vs Document-level) và cấu thành thời gian rà soát bằng mắt (Verification Cost 20-25s).",
            "Trần Cẩm Long",
            "Tuần 5",
            "Đã hoàn thành",
            "Bảng validation_accuracy_before_after.csv và hitl_operational_metrics.csv:\n- Bóc tách 7 ca lỗi: 6/7 do OCR đọc sai điểm/ngày/SĐT (85.71%), 1/7 do góc nghiêng lệch dòng bảng (14.29%), 0/7 do Rule Engine (0.00%).\n- Tiết kiệm thời gian: 81.25% theo trung vị (240s -> 45s), 78.50% theo trung bình 17 hồ sơ (240s -> 51.6s).\n- Tự động hóa cấp trường (Field-level): 88.02% (213/242 trường không cần sửa); Sửa trung bình: 1.8 ô/hồ sơ.",
            "Cung cấp luận cứ khoa học chính xác, minh bạch về số liệu và làm rõ tính tất yếu của chi phí kiểm tra bằng mắt theo đúng chỉ đạo phản biện số 1 & 3."
        ),
        (
            3,
            "Nâng cấp Cơ chế Chuyển Kiểm tra Thủ công & Xây dựng Bộ Unit Test Biên 60 Ca",
            "Cập nhật pipeline/rule_engine.py bổ sung cơ chế phát hiện tự động và chuyển sang kiểm tra thủ công (cờ needs_manual_review và danh sách lý do manual_review_reasons) khi hồ sơ khuyết thiếu trường bắt buộc hoặc chứa dữ liệu mâu thuẫn; xây dựng bộ Unit Test biên độc lập 60 ca (pipeline/test_rule_engine_boundary.py) kiểm thử các trường hợp điểm số ngay dưới/ngay trên ngưỡng, môn trùng, mã và tên môn không khớp, số âm, ký tự lạ.",
            "Nguyễn Bách Tùng",
            "Tuần 5",
            "Đã hoàn thành",
            "File rule_engine_boundary_test_results.csv và bộ test test_rule_engine_boundary.py đạt chuẩn tuyệt đối:\n- Tỷ lệ Chấp thuận Sai (FAR): 0.00% (0/42 ca vi phạm bị lọt lưới -> Tuyệt đối an toàn về mặt pháp lý học vụ).\n- Tỷ lệ Từ chối Sai (FRR): 0.00% (0/18 ca chuẩn bị bác bỏ oan).\n- Tỷ lệ chuyển sang HITL: 100.0% (42/42 ca bất thường được kích hoạt cờ kiểm tra thủ công).",
            "Thực hiện trọn vẹn yêu cầu kiểm thử Rule Engine riêng biệt và kiểm soát sai lệch quy chế theo chỉ đạo số 4 của GVHD."
        ),
        (
            4,
            "Xây dựng Danh mục 7 Ca Thất bại Thực tế & Chuẩn hóa Tên trường Lịch sử",
            "Xây dựng bảng danh mục chi tiết 7 ca thất bại thực tế (FAIL_01 đến FAIL_07) ghi rõ mã hồ sơ, loại mẫu, trường bị lỗi, giá trị AI trích xuất, giá trị thực tế chuẩn (Ground Truth), nguyên nhân gốc rễ và hành vi chuyển giao HITL an toàn; hoàn thiện logic xử lý tên trường lịch sử trong Rule Engine: lưu nguyên văn (Raw Text), chuẩn hóa đơn vị (Canonical Entity), làm rõ ý nghĩa mốc 15/05/2020 (Ngày hiệu lực phôi biểu mẫu ISO 9001:2015 - BM10/BM12 của Phòng Đào tạo) và mốc chuyển tiếp tên trường.",
            "Nguyễn Hưng Nguyên,\nTrần Cẩm Long",
            "Tuần 5",
            "Đã hoàn thành",
            "File failure_cases_catalog.csv tổng hợp chi tiết 7 ca thất bại điển hình trên ảnh chụp thực tế; Logic thẩm định tên trường lịch sử hoạt động chính xác trong pipeline/rule_engine.py, không tự ý coi tên cũ là vi phạm quy chế; Bổ sung kiểm tra mốc thời gian văn bản và tự động chuyển sang kiểm tra thủ công khi thiếu ngày lập.",
            "Đáp ứng trực tiếp yêu cầu của Thầy về việc lập bảng các trường hợp hệ thống còn thất bại và xử lý tên trường lịch sử theo văn bản chính thức."
        ),
        (
            5,
            "Tối ưu hóa Hiệu năng ONNX Runtime, Phân tách Độ trễ & Đóng gói 1-Click",
            "Export mô hình YOLOv11 sang ONNX opset 17/19; xây dựng kịch bản benchmark đa phần cứng (pipeline/benchmark_yolo_onnx.py) đo lường độ trễ và FPS qua 50 lần lặp độc lập trên CPU/GPU; phân định tường minh độ trễ riêng của YOLOv11 với tổng độ trễ End-to-End toàn quy trình (gồm tiền xử lý, YOLO, crop ảnh, VietOCR và Rule Engine); tích hợp công tắc toggle Engine lên Streamlit app.py; hoàn thiện bộ đóng gói 1-click (run_app.bat).",
            "Nguyễn Bách Tùng",
            "Tuần 5",
            "Đã hoàn thành",
            "Mô hình ONNX (yolo11_domain_adapted_best.onnx, 9.95 MB) hoạt động ổn định; Độ trễ riêng của YOLO: 208.97 ms trên CPU (tăng tốc 1.22x - 2.47x so với PyTorch), 93.7 FPS trên GPU; Độ trễ toàn bộ quy trình End-to-End: 2.42 giây trên CPU; Độ trung thực nhận diện đạt 100% (40/40 hộp biên trùng khớp); Bộ đóng gói tự động run_app.bat và HUONG_DAN_CAI_DAT.md hoàn tất.",
            "Làm rõ phép đo ONNX, phân định rõ độ trễ thành phần vs toàn quy trình, xóa bỏ nhận định cảm tính theo đúng chỉ đạo số 6 của GVHD."
        )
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
            if col_idx == 6:  # Trạng thái
                cell.font = font_bold
        ws.row_dimensions[r_idx].height = 88

    # Dòng 23: Trống
    ws.row_dimensions[23].height = 10

    # 5. MỤC: KHÓ KHĂN, VƯỚNG MẮC & GIẢI PHÁP ĐỀ XUẤT (Dòng 24)
    ws.merge_cells("A24:H24")
    sec4 = ws["A24"]
    sec4.value = " KHÓ KHĂN, VƯỚNG MẮC & GIẢI PHÁP ĐỀ XUẤT"
    sec4.font = font_section
    sec4.fill = fill_section
    sec4.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[24].height = 22

    # Tiêu đề bảng khó khăn (Dòng 25)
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

    # Dữ liệu bảng khó khăn (Dòng 26)
    ws.cell(row=26, column=1, value=1).alignment = align_top_center
    ws.cell(row=26, column=1).font = font_regular
    ws.cell(row=26, column=1).border = thin_border

    issue_b = (
        "1. Sai số lan truyền từ tầng OCR và góc chụp nghiêng: 7/17 hồ sơ kiểm thử ban đầu bị cảnh báo sai lệch (trong đó 6 ca do OCR đọc sai điểm/ngày/SĐT, 1 ca do chụp nghiêng lệch dòng bảng gom ô sai), khiến tỷ lệ thẩm định tự động hoàn toàn chỉ đạt 58.82%.\n"
        "2. Rủi ro pháp lý học vụ nếu hệ thống bỏ lọt hồ sơ vi phạm (False Acceptance) hoặc tự động kết luận sai khi thiếu trường bắt buộc / dữ liệu mâu thuẫn.\n"
        "3. Chi phí rà soát bằng mắt (Verification Cost 20-25s/hồ sơ) vẫn tồn tại ngay cả khi hồ sơ không cần sửa ô nào; tập kiểm thử N=17 hồ sơ còn nhỏ, cần mở rộng để bảo đảm tính khái quát hóa và độ tin cậy khi triển khai diện rộng."
    )
    ws.cell(row=26, column=2, value=issue_b).alignment = align_top_left
    ws.cell(row=26, column=2).font = font_regular
    ws.cell(row=26, column=2).border = thin_border

    issue_c = (
        "1. Tích hợp cơ chế Human-in-the-Loop (HITL): Người dùng chỉ cần rà soát và hiệu chỉnh trung bình 1.8 ô/hồ sơ, Rule Engine tự động tái thẩm định lập tức, nâng tỷ lệ chính xác thẩm định lên 100.0%, tiết kiệm 81.25% thời gian (trung vị) / 78.50% (trung bình 17 hồ sơ).\n"
        "2. Bổ sung cơ chế kích hoạt cờ chuyển kiểm tra thủ công (needs_manual_review) khi phát hiện thiếu trường bắt buộc hoặc dữ liệu mâu thuẫn; xây dựng bộ Unit Test 60 ca kiểm thử biên đạt tỷ lệ Chấp thuận Sai FAR = 0.00% (tuyệt đối không lọt vi phạm quy chế).\n"
        "3. Xây dựng Bảng Danh mục 7 ca thất bại (failure_cases_catalog.csv) ghi nhận nguyên nhân gốc rễ; lên kế hoạch mở rộng tập kiểm thử độc lập (Hold-out Test Set) theo nguyên tắc Document-level Split và quy trình đo thời gian công bằng độc lập cho Tuần 6."
    )
    ws.cell(row=26, column=3, value=issue_c).alignment = align_top_left
    ws.cell(row=26, column=3).font = font_regular
    ws.cell(row=26, column=3).border = thin_border

    issue_d = (
        "Nhóm kính báo cáo với Thầy các kết quả thực nghiệm chuẩn hóa vừa hoàn thành theo 6 góp ý phản biện của Thầy (bóc tách mAP vs accuracy từng trường, phân loại đủ 100% của 7 lỗi, 2 cách tính thời gian tiết kiệm, bộ unit test biên 60 ca với FAR = 0.00%, bảng 7 ca thất bại và làm rõ phép đo ONNX).\n\n"
        "Nhóm kính mong Thầy xem xét và cho ý kiến định hướng về:\n"
        "- Quy mô và cách phân chia tập kiểm thử độc lập mở rộng (Hold-out Test Set) từ 120 ảnh camera thực tế theo nguyên tắc Document-level Split.\n"
        "- Thiết kế quy trình thực nghiệm kiểm chứng thời gian HITL công bằng và độc lập cho tuần tiếp theo."
    )
    ws.cell(row=26, column=4, value=issue_d).alignment = align_top_left
    ws.cell(row=26, column=4).font = font_regular
    ws.cell(row=26, column=4).border = thin_border

    ws.merge_cells("E26:H26")
    issue_e = ws.cell(
        row=26, column=5,
        value="Hệ thống đã kiểm soát tuyệt đối nguy cơ kết luận sai (FAR = 0.00%), làm rõ ranh giới giữa AI tự động và chuyên viên rà soát (HITL), đáp ứng đầy đủ yêu cầu học thuật và tính khả thi thực tiễn trước khi mở rộng nghiệm thu."
    )
    issue_e.alignment = align_top_left
    issue_e.font = font_regular
    for col_i in range(5, 9):
        ws.cell(row=26, column=col_i).border = thin_border
    ws.row_dimensions[26].height = 145

    # Dòng 27: Trống
    ws.row_dimensions[27].height = 10

    # 6. MỤC: KẾ HOẠCH DỰ KIẾN TUẦN 6 (Dòng 28)
    ws.merge_cells("A28:H28")
    sec5 = ws["A28"]
    sec5.value = " KẾ HOẠCH DỰ KIẾN TUẦN 6"
    sec5.font = font_section
    sec5.fill = fill_section
    sec5.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[28].height = 22

    # Tiêu đề bảng kế hoạch Tuần 6 (Dòng 29)
    ws.cell(row=29, column=1, value="STT").alignment = align_center
    ws.cell(row=29, column=2, value="Hạng mục").alignment = align_center
    ws.cell(row=29, column=3, value="Đầu việc chuẩn bị").alignment = align_center
    ws.cell(row=29, column=4, value="Dự kiến").alignment = align_center
    ws.merge_cells("E29:H29")
    ws.cell(row=29, column=5, value="Ghi chú").alignment = align_center

    for col_i in range(1, 9):
        c = ws.cell(row=29, column=col_i)
        c.font = font_tbl_header
        c.fill = fill_tbl_header
        c.border = thin_border
    ws.row_dimensions[29].height = 26

    # Dữ liệu kế hoạch Tuần 6 (Dòng 30-32) - TUYỆT ĐỐI KHÔNG LIỆT KÊ VIẾT TIỂU LUẬN THEO YÊU CẦU CỦA USER
    w6_plans = [
        (
            1,
            "Xây dựng Tập Kiểm thử Độc lập Mở rộng (Hold-out Test Set) & Blind Testing",
            "Rà soát kho 120 ảnh chụp camera thực tế (dataset_anh_chup_thuc_te/); phân tách một tập kiểm thử độc lập mở rộng (Hold-out Test Set N=30 hồ sơ mới) tuân thủ nghiêm ngặt nguyên tắc Document-level Split (tất cả các góc chụp khác nhau của cùng một tờ đơn phải thuộc cùng một tập, không rò rỉ dữ liệu sang tập huấn luyện/tinh chỉnh); tiến hành kiểm thử mù (Blind Test) đo đạc lại mAP@0.5, mAP@0.5:0.95 và độ chính xác trích xuất từng trường.",
            "Tuần 6",
            "Bảo đảm tính độc lập khách quan và độ tin cậy khoa học khi đánh giá hệ thống trên tập dữ liệu hoàn toàn chưa từng thấy (Unseen Data)."
        ),
        (
            2,
            "Thiết lập Quy trình Đo lường HITL Công bằng & Đo Độ trễ Toàn quy trình End-to-End",
            "Thiết lập quy trình kiểm chứng thực nghiệm thời gian HITL công bằng: mời người tham gia độc lập (không phải thành viên phát triển hệ thống), cung cấp tài liệu hướng dẫn chuẩn; tách biệt nhóm người dùng nhập liệu thủ công với nhóm người dùng thẩm định có hệ thống hỗ trợ trên cùng tập hồ sơ đối chứng chuẩn (chuẩn bị độc lập); đo đạc chi tiết từng thành phần thời gian (tải ảnh, AI suy luận, chuyên viên đọc rà soát bằng mắt, sửa ô sai và xác nhận lưu); đo đạc độ trễ toàn quy trình End-to-End (CPU vs GPU).",
            "Tuần 6",
            "Cung cấp bằng chứng thực nghiệm khách quan, minh bạch và loại trừ định kiến chủ quan trong đo lường công thái học - vận hành."
        ),
        (
            3,
            "Kiểm thử Đóng gói Đa Phần cứng & Chuẩn bị Kịch bản Live Demo Nghiệm thu",
            "Kiểm thử tính tương thích và độ ổn định của gói triển khai 1-click (HCMUTE_DocAI_Demo_Package) trên các cấu hình máy tính văn phòng thực tế (Windows 10/11, CPU tiêu chuẩn Core i3/i5, không GPU); tinh chỉnh ngưỡng tin cậy (confidence thresholds) và các luật quy chế theo phản hồi của GVHD sau báo cáo Tuần 5; chuẩn bị kịch bản tương tác trực tiếp (Live Demo) phục vụ đánh giá nghiệm thu đề tài.",
            "Tuần 6",
            "Bảo đảm hệ thống vận hành mượt mà, sẵn sàng chuyển giao và trình diễn thực tế trước GVHD và hội đồng thẩm định chuyên môn."
        )
    ]

    for r_idx, (stt, item, prep, due, note) in enumerate(w6_plans, start=30):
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
        ws.row_dimensions[r_idx].height = 54

    # Thiết lập độ rộng cột (Column Widths)
    col_widths = {
        "A": 7.0,
        "B": 26.0,
        "C": 42.0,
        "D": 19.0,
        "E": 12.0,
        "F": 16.0,
        "G": 38.0,
        "H": 26.0
    }
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    wb.save(output_path)
    print(f"✅ Đã xuất thành công file Excel Báo cáo tiến độ Tuần 5 tại: {output_path}")
    return output_path


if __name__ == "__main__":
    create_progress_report_excel()
