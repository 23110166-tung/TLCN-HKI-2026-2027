# -*- coding: utf-8 -*-
"""
Export Báo cáo tiến độ Tuần 8 - Tiểu luận CNTT to Excel (.xlsx)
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
OUTPUT_EXCEL = os.path.join(BASE_DIR, "Bao_Cao_Tien_Do_Tuan_8_TLCN.xlsx")
DEMO_EXCEL = os.path.join(BASE_DIR, "HCMUTE_DocAI_Demo_Package", "Bao_Cao_Tien_Do_Tuan_8_TLCN.xlsx")


def create_progress_report_excel(output_path=OUTPUT_EXCEL):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tuần 8"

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
    cell_a1.value = "Báo cáo tiến độ Tuần 8 - Tiểu luận CNTT"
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
        (7, "Thời gian:", "Tuần 8 (Tổng kết & hoàn thiện hồ sơ bảo vệ Hội đồng)"),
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

    # 3. Mục tiêu & kế hoạch Tuần 8 (Dòng 9-14)
    ws.merge_cells("A9:H9")
    sec2 = ws["A9"]
    sec2.value = " Mục tiêu & kế hoạch Tuần 8"
    sec2.font = font_section
    sec2.fill = fill_section
    sec2.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[9].height = 22

    objectives = [
        "Xây dựng công cụ bấm giờ & ghi log tự động 5 giai đoạn (hitl_timer_app.py) và tổ chức hoàn tất thực nghiệm bấm giờ HITL đối chứng chéo 90 lượt thực tế (N = 3 người tham gia, 45 MANUAL + 45 AI_HITL, 0 vi phạm Memory Bias), chấm điểm độc lập với nhãn gốc (Independent GT).",
        "Phân tích định lượng toàn diện 90 lượt HITL (tách bạch tổng thời gian gồm chờ AI đồng bộ với công sức thao tác trực tiếp của con người, mức tự động hóa cấp trường, chi phí rà soát Zero-edit và bằng chứng chặn vi phạm thật) kèm biểu đồ trực quan week8_hitl_90trials_analysis.png.",
        "Cập nhật đồng bộ toàn bộ cuốn bản thảo báo cáo Tiểu luận chính (Ban_Thao_Tieu_Luan_Chuyen_Nganh_AI_HCMUTE.docx) theo chuẩn A4, loại bỏ 100% số liệu ước lượng cũ và khớp hoàn toàn kết quả Tuần 1–8 (RQ1–RQ5, 6 hình vẽ, 9 bảng số liệu).",
        "Nâng cấp bộ Slide bảo vệ Hội đồng (Slide_Bao_Ve_TLCN_Hoi_Dong.pptx), kịch bản thuyết trình & bộ câu hỏi phản biện (Kich_Ban_Bao_Ve_TLCN_Hoi_Dong.docx) và Tab 4 Dashboard thực nghiệm trên ứng dụng Web app.py.",
        "Làm mới tài liệu hướng dẫn (README.md, HUONG_DAN_CAI_DAT.md), kiểm thử tự động bộ 60 ca biên Rule Engine và đóng gói lại gói nộp hoàn chỉnh HCMUTE_DocAI_Demo_Package.zip.",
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
        ws.row_dimensions[idx].height = 34
    ws.row_dimensions[15].height = 10

    # 4. Phân công chi tiết công việc Tuần 8 (Dòng 16-22)
    ws.merge_cells("A16:H16")
    sec3 = ws["A16"]
    sec3.value = " Phân công chi tiết công việc Tuần 8"
    sec3.font = font_section
    sec3.fill = fill_section
    sec3.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[16].height = 22

    headers_t8 = ["STT", "Hạng mục / module", "Đầu việc chi tiết", "Người phụ trách", "Dự kiến", "Trạng thái", "Kết quả / deliverables", "Ghi chú"]
    for col_idx, h_name in enumerate(headers_t8, start=1):
        cell = ws.cell(row=17, column=col_idx, value=h_name)
        cell.font = font_tbl_header
        cell.fill = fill_tbl_header
        cell.alignment = align_center
        cell.border = thin_border
    ws.row_dimensions[17].height = 26

    tasks_data = [
        (
            1,
            "Công cụ bấm giờ & thực nghiệm HITL đối chứng chéo 90 lượt thật",
            "Phát triển ứng dụng bấm giờ chuyên biệt hitl_timer_app.py (cổng 8502, launcher run_hitl_timer.bat) tự động ghi nhận 5 giai đoạn thời gian (t_upload, t_ai_infer, t_review, t_edit, t_confirm) và nâng cấp pipeline/hitl_fair_protocol.py chấm độc lập cả MANUAL lẫn AI_HITL theo nhãn gốc; tổ chức 3 thành viên (P01, P02, P03) chạy trọn vẹn 90 lượt đo thực tế (mỗi người 15 MANUAL + 15 AI_HITL trên 2 tập tách biệt).",
            "Nguyễn Bách Tùng,\nNguyễn Hưng Nguyên,\nTrần Cẩm Long",
            "Tuần 8",
            "Đã hoàn thành",
            "Hoàn tất 90/90 lượt đo thực tế (hitl_raw_timing_logs.csv, hitl_fair_trial_summary.csv, hitl_fair_trial_per_participant.csv, 0 vi phạm Memory Bias):\n- Thời gian thao tác trực tiếp của người (Review + Edit + Confirm): giảm 66.11% trung vị (105.50s → 35.75s) và giảm 61.91% trung bình (102.92s → 39.20s).\n- Tổng thời gian (gồm chờ AI đồng bộ TB 58.5s): giảm 13.42% trung vị (105.71s → 91.52s) và 4.86% trung bình (103.12s → 98.10s).\n- Tự động hóa cấp trường: 98.21% (1.368/1.393 ô), chỉ sửa TB 0.56 ô/hồ sơ; Zero-edit đạt 68.89% (31/45 hồ sơ, chi phí rà soát 32.23s).\n- An toàn phát hiện vi phạm: AI_HITL chặn 3/3 lượt vi phạm (FAR = 0.00% trên FTEST_012 & FTEST_021), trong khi MANUAL bỏ sót lỗi MSSV 7 số trên FTEST_021 ở 2/2 lượt đo.",
            "Chứng minh bằng chứng thực nghiệm có log thô từng giây; giữ nguyên mã nguồn đóng băng trong suốt 90 lượt đo.",
        ),
        (
            2,
            "Phân tích lỗi gốc rễ từ 90 lượt HITL & vẽ biểu đồ thực nghiệm",
            "Kiểm tra toàn bộ 18 ca sai lệch phán quyết/nhãn sau HITL so với Independent GT (Post-HITL 27/45 tuyệt đối, 33/45 phán quyết), bóc tách chính xác từng nhóm nguyên nhân và xuất biểu đồ công bố week8_hitl_90trials_analysis.png.",
            "Nguyễn Hưng Nguyên,\nTrần Cẩm Long",
            "Tuần 8",
            "Đã hoàn thành",
            "Phân rã minh bạch 18 ca lệch GT:\n- 5 ca thuộc T06_BAN_SAO_SO_GOC (phôi giấy không in ô MSSV).\n- 12 ca cảnh báo bảo thủ WARNING: lỗi OCR '@' → '0' trên T03 (FTEST_009) rò chuỗi 'hcmute' vào trường tên trường gây kích hoạt [R17]/[R1B]; danh mục CTĐT mẫu chưa có 2 mã Anh văn nâng cao ENGL430437/ENGL530537 gây kích hoạt [R41] trên T07 (FTEST_019).\n- Chỉ 1 ca bỏ sót chỉnh sửa của người đo (FTEST_003).\nXuất biểu đồ week8_hitl_90trials_analysis.png đồng bộ cả 2 thư mục.",
            "Không vá đè ngược code để giữ toàn vẹn dữ liệu thực nghiệm; đưa trực tiếp vào mục Phân tích lỗi & Hướng phát triển.",
        ),
        (
            3,
            "Hoàn thiện cuốn Bản thảo Tiểu luận Word (đồng bộ Tuần 1–8)",
            "Xây dựng script pipeline/export_thesis_manuscript_docx.py tái lập tự động toàn bộ cuốn báo cáo chuẩn A4, rà soát loại bỏ 100% số liệu ước lượng cũ (tháng 11 đầu kỳ) và đồng bộ nhất quán toàn bộ kết quả RQ1–RQ5, 6 hình vẽ, 9 bảng biểu.",
            "Nguyễn Bách Tùng",
            "Tuần 8",
            "Đã hoàn thành",
            "Xuất hoàn chỉnh Ban_Thao_Tieu_Luan_Chuyen_Nganh_AI_HCMUTE.docx (chuẩn A4, 14 bảng, 6 hình độ phân giải cao):\n- Khớp 100% số liệu đĩa cứng: VietOCR Exact Match 51.67% → 69.78% (CER 50.62% → 42.98%), YOLOv11n mAP@0.5 10.53% → 34.72%, Blind Test v2 3 tầng, 60/60 ca biên Rule Engine, 90 lượt HITL thật và ONNX/End-to-End Hardware Benchmark.",
            "Đã chạy kiểm tra tự động xác nhận 0 số liệu cũ sót lại trong toàn văn bản.",
        ),
        (
            4,
            "Cập nhật bộ Slide bảo vệ Hội đồng, Kịch bản 15 phút & Tab 4 Web App",
            "Cập nhật pipeline/export_final_defense_deck_and_script.py tích hợp slide chuyên biệt cho Thực nghiệm HITL 90 lượt (17 slide + Speaker Notes), bổ sung câu hỏi phản biện về 58.5s chờ AI đồng bộ; nâng cấp Tab 4 của app.py hiển thị đồng bộ Blind Test v2, biểu đồ 3 tầng và kết quả 90 lượt HITL thật.",
            "Nguyễn Bách Tùng,\nTrần Cẩm Long",
            "Tuần 8",
            "Đã hoàn thành",
            "Hoàn thiện:\n- Slide_Bao_Ve_TLCN_Hoi_Dong.pptx (17 slide 16:9, đầy đủ Speaker Notes).\n- Kich_Ban_Bao_Ve_TLCN_Hoi_Dong.docx (phân vai 3 thành viên 15 phút, 3 kịch bản Live Demo, 12 câu hỏi phản biện Hội đồng).\n- app.py (Tab 4 hiển thị đồng bộ RQ1–RQ5, Blind Test v2, 60 ca biên, 90 lượt HITL thật, End-to-End CPU/GPU thực tế).",
            "Đảm bảo 100% thống nhất số liệu giữa Tiểu luận Word, Slide bảo vệ và Demo Web App.",
        ),
        (
            5,
            "Làm mới tài liệu cài đặt, kiểm thử tự động & đóng gói lại bản nộp .zip",
            "Cập nhật README.md và HUONG_DAN_CAI_DAT.md theo đúng số liệu Tuần 8 và phạm vi triển khai chuẩn; đồng bộ toàn bộ mã nguồn, trọng số, biểu đồ và báo cáo sang HCMUTE_DocAI_Demo_Package; chạy kiểm thử cú pháp + 60 ca biên Rule Engine và nén lại HCMUTE_DocAI_Demo_Package.zip.",
            "Nguyễn Bách Tùng,\nNguyễn Hưng Nguyên",
            "Tuần 8",
            "Đã hoàn thành",
            "Gói nộp HCMUTE_DocAI_Demo_Package.zip đã được đóng gói mới, kiểm tra toàn vẹn (0 tệp hỏng, đã dọn sạch __pycache__), tích hợp đủ trọng số YOLO (.pt/.onnx) & VietOCR (.pth), bộ báo cáo/slide và 1-click launcher (run_app.bat, run_hitl_timer.bat).\nUnit test Rule Engine trong gói đạt 60/60 (100%, FAR = 0.00%, FRR = 0.00%).",
            "Sẵn sàng nộp Hội đồng và chạy demo ngoại tuyến trên máy tính phòng bảo vệ.",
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
        ws.row_dimensions[r_idx].height = 132 if r_idx == 18 else (112 if r_idx == 19 else 98)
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
            "Trong 90 lượt đo HITL thực tế, công cụ bấm giờ chạy suy luận AI đồng bộ nên người kiểm thử phải chờ trung bình 58.5s/hồ sơ (chiếm 59.6% tổng thời gian AI_HITL), khiến mức tiết kiệm tổng thời gian chỉ đạt 13.42% trung vị dù công sức thao tác người đã giảm tới 66.11% (105.50s → 35.75s).",
            "Báo cáo trung thực cả hai chỉ số (Tổng thời gian đồng bộ -13.42% và Công sức thao tác trực tiếp của con người -66.11% trung vị / -61.91% trung bình) kèm phân rã 5 giai đoạn; đề xuất kiến trúc hàng đợi chạy nền bất đồng bộ (Async Worker Queue + Batch/ONNX VietOCR) ở mục Hướng phát triển để triệt tiêu 58.5s chờ đồng bộ khi triển khai thực tế.",
            "Kính nhờ Thầy góp ý về cách trình bày tách bạch thời gian chờ máy đồng bộ và thời gian thao tác người trong slide bảo vệ Hội đồng.",
            "Là luận điểm kỹ thuật giàu giá trị thực tiễn khi trả lời phản biện về tốc độ triển khai.",
        ),
        (
            2,
            "Phát hiện 2 ca cảnh báo bảo thủ lặp lại trong thực nghiệm 90 lượt: (a) OCR đọc nhầm '@' thành '0' trên đơn T03 (FTEST_009) làm chuỗi 'hcmute' lọt vào trường tên trường kích hoạt [R1B]; (b) danh mục CTĐT mẫu chưa có 2 mã ENGL430437/ENGL530537 nên [R41] báo WARNING trên T07 (FTEST_019). Ngoài ra, hạng mục quét đối chứng 30 tờ giấy bằng app CamScanner chưa kịp hoàn tất trước hạn chốt tuần 8.",
            "Giữ nguyên kỷ luật đóng băng không sửa code đè lên dữ liệu đo để bảo toàn tính khách quan; phân tích rõ nguyên nhân gốc rễ cả 2 lỗi phần mềm và đặc thù phôi T06 trong Chương 3–4 của tiểu luận và slide bảo vệ. Đối với đối chứng app CamScanner, nhóm có thể bổ sung khảo sát gọn trên 10 mẫu đại diện T01–T10 nếu kịp trước ngày bảo vệ hoặc giữ ở hướng phát triển.",
            "Xin Thầy duyệt chốt phạm vi hiện tại của cuốn bản thảo Tiểu luận Word và bộ 17 slide bảo vệ trước khi nhóm in ấn và diễn tập.",
            "Toàn bộ minh chứng thô (CSV/JSON/PNG) đã được lưu đầy đủ trong gói nộp.",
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
        ws.row_dimensions[r_idx].height = 114
    ws.row_dimensions[28].height = 10

    # 6. Kế hoạch chuẩn bị bảo vệ Hội đồng (Dòng 29-33)
    ws.merge_cells("A29:H29")
    sec5 = ws["A29"]
    sec5.value = " Kế hoạch chuẩn bị bảo vệ trước Hội đồng"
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

    next_plans = [
        (
            1,
            "Chỉnh sửa hoàn thiện theo góp ý cuối của GVHD & in nộp quyển",
            "Tiếp thu góp ý của TS. Bùi Mạnh Quân đối với cuốn Ban_Thao_Tieu_Luan_Chuyen_Nganh_AI_HCMUTE.docx và bộ 17 slide Slide_Bao_Ve_TLCN_Hoi_Dong.pptx; kiểm tra căn trang Word, mục lục tự động và đóng quyển nộp khoa đúng hạn.",
            "Trước bảo vệ",
            "Đảm bảo chuẩn thể thức trình bày của Khoa CNTT - HCMUTE.",
        ),
        (
            2,
            "Chuẩn bị bộ mẫu Live Demo & quay video dự phòng 2 phút",
            "Kiểm tra chạy thử gói 1-click run_app.bat trên máy tính mang đi bảo vệ; gom sẵn 3–4 hồ sơ mẫu đại diện (VALID, INVALID BTEST_020/FTEST_021 sai MSSV 7 số, bảng điểm T10) và quay sẵn video màn hình Live Demo 2 phút dự phòng sự cố phần cứng.",
            "Trước bảo vệ",
            "Tránh mọi rủi ro kỹ thuật trong 15 phút bảo vệ trước Hội đồng.",
        ),
        (
            3,
            "Diễn tập nhóm 15 phút & ôn tập 12 câu hỏi phản biện Hội đồng",
            "Chạy thử bấm giờ đúng phân vai 3 thành viên (Tùng ~4.5p, Nguyên ~5.5p, Long ~5p) theo Kich_Ban_Bao_Ve_TLCN_Hoi_Dong.docx; tập trung luyện trả lời các câu hỏi về 2 mô hình học sâu, kiểm thử mù 3 tầng, 58.5s chờ AI đồng bộ và an toàn FAR = 0%.",
            "Trước bảo vệ",
            "Đảm bảo phối hợp chuyển lời trơn tru và nắm chắc toàn bộ số liệu thực chứng.",
        ),
    ]

    for r_idx, (stt, item, prep, due, note) in enumerate(next_plans, start=31):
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
        "G": 45.0,
        "H": 26.0,
    }
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    wb.save(output_path)
    if os.path.exists(os.path.dirname(DEMO_EXCEL)):
        shutil.copy2(output_path, DEMO_EXCEL)
    print(f"[OK] Đã xuất file Excel Báo cáo tiến độ Tuần 8 tại: {output_path}")
    print(f"[OK] Đã đồng bộ sang: {DEMO_EXCEL}")
    return output_path


if __name__ == "__main__":
    create_progress_report_excel()
