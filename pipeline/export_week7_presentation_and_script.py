# -*- coding: utf-8 -*-
"""
Tạo đồng bộ bộ tài liệu báo cáo sớm Tuần 7 cho nhóm TLCN:
1. Slide thuyết trình PowerPoint: Slide_Bao_Cao_Tuan_7_TLCN.pptx (10 slide 16:9 + Speaker Notes chi tiết từng slide)
2. Kịch bản thuyết trình & Q&A Word: Kich_Ban_Thuyet_Trinh_Tuan_7_TLCN.docx (chia vai 3 thành viên, lời thoại từng slide, bảng số liệu tra cứu nhanh, 6 câu hỏi phản biện dự kiến)
3. Tự động vẽ 2 biểu đồ thực chứng từ các file CSV đã chạy trong HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2/.
"""

import os
import sys
import shutil
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from docx import Document
from docx.shared import Inches as DocxInches, Pt as DocxPt, RGBColor as DocxRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACT_DIR = os.path.join(BASE_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
DEMO_DIR = os.path.join(BASE_DIR, "HCMUTE_DocAI_Demo_Package")

OUT_PPTX = os.path.join(BASE_DIR, "Slide_Bao_Cao_Tuan_7_TLCN.pptx")
OUT_DOCX = os.path.join(BASE_DIR, "Kich_Ban_Thuyet_Trinh_Tuan_7_TLCN.docx")
CHART_FIELDS = os.path.join(ARTIFACT_DIR, "week7_field_accuracy_3tiers.png")
CHART_TIERS = os.path.join(ARTIFACT_DIR, "week7_verdict_3tiers_overview.png")


def load_verified_metrics():
    """Đọc số liệu trực tiếp từ 3 file CSV đã chạy thực tế."""
    df_clean = pd.read_csv(os.path.join(ARTIFACT_DIR, "final_blind_test_frozen_clean_field_accuracy.csv"))
    df_sim = pd.read_csv(os.path.join(ARTIFACT_DIR, "final_blind_test_frozen_simscan_field_accuracy.csv"))
    df_real = pd.read_csv(os.path.join(ARTIFACT_DIR, "final_blind_test_real_scanned_field_accuracy.csv"))
    return df_clean, df_sim, df_real


def generate_charts(df_clean, df_sim, df_real):
    """Vẽ 2 biểu đồ thực chứng độ phân giải cao (300 DPI) từ CSV."""
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Calibri"]
    plt.rcParams["axes.unicode_minus"] = False

    # 1. Biểu đồ so sánh độ chính xác theo từng trường trên 3 tầng
    keys = ["student_id", "student_name", "phone", "course_code", "score", "credits", "signature", "stamp"]
    labels = ["MSSV", "Họ tên", "SĐT", "Mã môn", "Điểm 10", "Tín chỉ", "Chữ ký", "Mộc đỏ"]

    def _get_vals(df):
        mp = dict(zip(df["Ma_Truong"], df["Exact_Match_%"]))
        return [float(mp.get(k, 0.0)) for k in keys]

    v_clean = _get_vals(df_clean)
    v_sim = _get_vals(df_sim)
    v_real = _get_vals(df_real)

    x = np.arange(len(labels))
    w = 0.26
    fig, ax = plt.subplots(figsize=(10.2, 4.4), dpi=220)
    b1 = ax.bar(x - w, v_clean, w, label="Tầng 1: Kiểm thử mù tài liệu số (frozen_clean)", color="#1B365D")
    b2 = ax.bar(x, v_sim, w, label="Tầng 2: Kiểm thử mù mô phỏng quét (frozen_simscan)", color="#2E75B6")
    b3 = ax.bar(x + w, v_real, w, label="Tầng 3: Stress-test ảnh chụp tay (real_scanned)", color="#D97706")

    ax.set_ylabel("Độ chính xác khớp chính xác (%)", fontsize=10, fontweight="bold", color="#1B365D")
    ax.set_title("So sánh độ chính xác cấp trường trên 3 tầng thực nghiệm Tuần 7 (N = 30 hồ sơ/tầng)", fontsize=11.5, fontweight="bold", color="#1B365D", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 115)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", ncol=1, fontsize=8.5, frameon=True, facecolor="white", framealpha=0.92)

    for bars in (b1, b2, b3):
        for bar in bars:
            h_val = bar.get_height()
            ax.annotate(
                f"{h_val:.0f}%",
                xy=(bar.get_x() + bar.get_width() / 2.0, h_val),
                xytext=(0, 2),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.3,
                fontweight="bold",
                color="#222222",
            )

    plt.tight_layout()
    plt.savefig(CHART_FIELDS, dpi=220)
    plt.close(fig)

    # 2. Biểu đồ tổng quan 3 tầng (Thẩm định trước HITL vs Field-level Overall)
    overall_clean = float(df_clean.loc[df_clean["Ma_Truong"] == "OVERALL", "Exact_Match_%"].iloc[0])
    overall_sim = float(df_sim.loc[df_sim["Ma_Truong"] == "OVERALL", "Exact_Match_%"].iloc[0])
    overall_real = float(df_real.loc[df_real["Ma_Truong"] == "OVERALL", "Exact_Match_%"].iloc[0])

    cats = [
        "Tầng 1:\nTài liệu số\n(frozen_clean)",
        "Tầng 2:\nMô phỏng quét\n(frozen_simscan)",
        "Tầng 3:\nẢnh chụp cầm tay\n(real_scanned)",
    ]
    verdict_vals = [66.67, 60.00, 26.67]
    field_vals = [overall_clean, overall_sim, overall_real]

    x2 = np.arange(len(cats))
    w2 = 0.32
    fig2, ax2 = plt.subplots(figsize=(6.8, 4.1), dpi=220)
    r1 = ax2.bar(x2 - w2 / 2, field_vals, w2, label="Chính xác cấp trường tổng hợp (%)", color="#1B365D")
    r2 = ax2.bar(x2 + w2 / 2, verdict_vals, w2, label="Thẩm định đúng trước HITL (%)", color="#2E75B6")

    ax2.set_ylabel("Tỷ lệ (%)", fontsize=10, fontweight="bold", color="#1B365D")
    ax2.set_title("Khoảng cách miền giữa tài liệu chuẩn và ảnh chụp tay", fontsize=11, fontweight="bold", color="#1B365D", pad=10)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(cats, fontsize=9, fontweight="bold")
    ax2.set_ylim(0, 95)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper right", fontsize=8.5, frameon=True)

    for bars in (r1, r2):
        for bar in bars:
            h_val = bar.get_height()
            ax2.annotate(
                f"{h_val:.1f}%",
                xy=(bar.get_x() + bar.get_width() / 2.0, h_val),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
            )

    plt.tight_layout()
    plt.savefig(CHART_TIERS, dpi=220)
    plt.close(fig2)


def build_pptx(output_path=OUT_PPTX):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    BLUE = RGBColor(0x2E, 0x75, 0xB6)
    LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFB)
    CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
    ACCENT_AMBER = RGBColor(0xD9, 0x77, 0x06)
    ACCENT_GREEN = RGBColor(0x15, 0x80, 0x3D)
    TEXT_DARK = RGBColor(0x1F, 0x29, 0x37)
    TEXT_MUTED = RGBColor(0x4B, 0x55, 0x63)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    BORDER = RGBColor(0xD1, 0xD5, 0xDB)

    def _set_bg(slide, color):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = color

    def _add_header(slide, title_text, subtitle_text, page_num):
        _set_bg(slide, LIGHT_BG)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(11.4), Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = WHITE

        tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.62), Inches(11.4), Inches(0.32))
        tf2 = tb2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = subtitle_text
        p2.font.name = "Calibri"
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

        # Footer
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(10.0), Inches(0.28))
        pf = ft.text_frame.paragraphs[0]
        pf.text = "Báo cáo tiến độ Tuần 7 — Tiểu luận chuyên ngành AI (HCMUTE) | GVHD: TS. Bùi Mạnh Quân"
        pf.font.name = "Calibri"
        pf.font.size = Pt(9.5)
        pf.font.color.rgb = TEXT_MUTED

        pg = slide.shapes.add_textbox(Inches(12.0), Inches(7.12), Inches(0.8), Inches(0.28))
        pp = pg.text_frame.paragraphs[0]
        pp.text = f"{page_num} / 10"
        pp.alignment = PP_ALIGN.RIGHT
        pp.font.name = "Calibri"
        pp.font.size = Pt(9.5)
        pp.font.bold = True
        pp.font.color.rgb = NAVY

    def _add_card(slide, left, top, width, height, title, bullets, accent=BLUE, title_size=14.5, body_size=12):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = BORDER
        card.line.width = Pt(1.0)

        top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = accent
        top_bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.16), Inches(width - 0.36), Inches(height - 0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.name = "Calibri"
        p0.font.size = Pt(title_size)
        p0.font.bold = True
        p0.font.color.rgb = NAVY
        p0.space_after = Pt(6)

        for b in bullets:
            p = tf.add_paragraph()
            p.text = f"• {b}"
            p.font.name = "Calibri"
            p.font.size = Pt(body_size)
            p.font.color.rgb = TEXT_DARK
            p.space_after = Pt(4.5)
        return card

    def _set_notes(slide, notes_text):
        ns = slide.notes_slide
        ns.notes_text_frame.text = notes_text

    # ==================== SLIDE 1: TRANG BÌA ====================
    s1 = prs.slides.add_slide(blank)
    _set_bg(s1, NAVY)
    stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.65), Inches(13.333), Inches(0.85))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = BLUE
    stripe.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(0.65), Inches(11.6), Inches(0.9))
    p = tb.text_frame.paragraphs[0]
    p.text = "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP. HỒ CHÍ MINH (HCMUTE)\nTiểu luận chuyên ngành Trí tuệ Nhân tạo — Học kỳ I, năm học 2026–2027"
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    tb_t = s1.shapes.add_textbox(Inches(0.85), Inches(1.85), Inches(11.6), Inches(2.2))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "Báo cáo tiến độ Tuần 7"
    pt.font.name = "Calibri"
    pt.font.size = Pt(38)
    pt.font.bold = True
    pt.font.color.rgb = WHITE

    pt2 = tf_t.add_paragraph()
    pt2.text = "Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu"
    pt2.font.name = "Calibri"
    pt2.font.size = Pt(20)
    pt2.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    pt2.space_before = Pt(10)

    tb_i = s1.shapes.add_textbox(Inches(0.85), Inches(4.55), Inches(11.6), Inches(1.8))
    tf_i = tb_i.text_frame
    tf_i.word_wrap = True
    for line in [
        "Giảng viên hướng dẫn: TS. Bùi Mạnh Quân",
        "Sinh viên thực hiện: Nguyễn Bách Tùng (23110166) — Nguyễn Hưng Nguyên (23110035) — Trần Cẩm Long (23110122)",
        "Ngày báo cáo: 23/11/2026",
    ]:
        pi = tf_i.add_paragraph()
        pi.text = line
        pi.font.name = "Calibri"
        pi.font.size = Pt(14.5)
        pi.font.color.rgb = WHITE
        pi.space_after = Pt(6)

    tb_b = s1.shapes.add_textbox(Inches(0.85), Inches(6.82), Inches(11.6), Inches(0.5))
    pb = tb_b.text_frame.paragraphs[0]
    pb.text = "Trọng tâm Tuần 7: Tiền xử lý scan & căn cột bảng điểm (cv2)  |  Đóng băng pipeline & kiểm thử mù 3 tầng  |  Chuẩn bị thực nghiệm bấm giờ HITL"
    pb.font.name = "Calibri"
    pb.font.size = Pt(13)
    pb.font.bold = True
    pb.font.color.rgb = WHITE
    _set_notes(
        s1,
        "[Người trình bày gợi ý: Nguyễn Bách Tùng — ~30 giây]\n"
        "- Chào Thầy Quân, giới thiệu nhóm và chủ đề báo cáo Tuần 7.\n"
        "- Nêu ngắn gọn 3 điểm trọng tâm nhóm sẽ trình bày hôm nay: (1) nâng cấp tiền xử lý scan và căn cột bảng điểm, (2) đóng băng pipeline và chạy kiểm thử mù độc lập 1 lần duy nhất tách bạch 3 tầng thực nghiệm, (3) kế hoạch bấm giờ HITL công bằng ở Tuần 8.",
    )

    # ==================== SLIDE 2: TỔNG QUAN TIẾN ĐỘ TUẦN 7 ====================
    s2 = prs.slides.add_slide(blank)
    _add_header(s2, "Tổng quan mục tiêu và kết quả hoàn thành Tuần 7", "Bám sát kế hoạch Tuần 7 và giữ nghiêm kỷ luật kiểm thử mù độc lập", 2)

    _add_card(
        s2, 0.55, 1.35, 5.95, 2.55,
        "1. Đóng băng pipeline & kiểm thử mù v2 (Hoàn thành)",
        [
            "Sinh 30 hồ sơ hoàn toàn mới (BTEST_001–BTEST_030, seed 20261123), loại trừ 100% 140 MSSV, 128 họ tên, 117 SĐT cũ.",
            "Chạy đánh giá đúng 1 lần duy nhất sau khi đóng băng mã nguồn trên 2 chế độ: tài liệu số (75.14%) và mô phỏng quét (73.86%).",
            "Không tinh chỉnh ngược mã nguồn sau khi mở kết quả.",
        ],
        accent=NAVY,
    )
    _add_card(
        s2, 6.80, 1.35, 5.95, 2.55,
        "2. Tiền xử lý scan & căn cột bảng điểm cv2 (Hoàn thành)",
        [
            "Nâng cấp document_scanner.py: tự xoay EXIF, cắt 4 góc giấy, nắn phẳng phối cảnh, tẩy bóng đổ Magic Color.",
            "Bổ sung nhận diện mộc tròn hình học và căn 10 cột bảng điểm theo 11 đường kẻ dọc thực tế (Sobel X + mở hình thái dọc).",
            "Bảng điểm giấy quét từng trang khớp điểm 84.8%–96.2%, không suy giảm trên ảnh cổng đào tạo.",
        ],
        accent=BLUE,
    )
    _add_card(
        s2, 0.55, 4.18, 5.95, 2.65,
        "3. Khảo sát giới hạn ảnh chụp tay & Rule Engine (Hoàn thành)",
        [
            "In và chụp camera cầm tay 30 hồ sơ giấy (FTEST_001–030) sau khi sửa font tên trường mới (mốc 01/01/2026) và neo mộc/chữ ký.",
            "Đo khoảng cách miền thực địa (tăng từ 2/30 lên 8/30, FAR = 0.00%, mộc đỏ 100%) để chốt quy chuẩn đầu vào.",
            "Tái xác minh Rule Engine 60 ca biên: 60/60 (100%), FAR = 0.00%, FRR = 0.00%; đồng bộ sang gói Demo Package.",
        ],
        accent=ACCENT_AMBER,
    )
    _add_card(
        s2, 6.80, 4.18, 5.95, 2.65,
        "4. Chuẩn bị thực nghiệm bấm giờ HITL (Đang triển khai)",
        [
            "Hoàn tất lịch đối chứng chéo hitl_trial_schedule.csv: 90 lượt đo cho N = 3 người tham gia độc lập (P01–P03).",
            "Tách 2 tập SET_A / SET_B và đảo thứ tự MANUAL vs AI_HITL chống hiệu ứng học thuộc.",
            "Sẵn sàng tổ chức bấm giờ thu log thô và đối chứng bản quét app CamScanner ở Tuần 8.",
        ],
        accent=ACCENT_GREEN,
    )
    _set_notes(
        s2,
        "[Nguyễn Bách Tùng — ~45 giây]\n"
        "- Tuần 7 nhóm đã hoàn thành 4/5 đầu việc chính, riêng phần bấm giờ HITL đã xong lịch và biểu mẫu để sang Tuần 8 mời người đo thực tế.\n"
        "- Điểm quan trọng nhất tuần này là nhóm đã phát hiện sớm rủi ro rò rỉ tập test khi tinh chỉnh theo ảnh chụp thực địa, nên đã tách bạch thành 3 tầng thực nghiệm và đóng băng code để chạy kiểm thử mù mới hoàn toàn 1 lần duy nhất.",
    )

    # ==================== SLIDE 3: TIỀN XỬ LÝ SCAN & CĂN CỘT CV2 ====================
    s3 = prs.slides.add_slide(blank)
    _add_header(s3, "Nâng cấp kỹ thuật: Auto Document Scanner và căn cột bảng điểm (cv2)", "Xử lý hiện tượng cong giấy, bóng đổ và lệch cột giữa bản in A4 với ảnh cổng đào tạo", 3)

    _add_card(
        s3, 0.55, 1.35, 5.95, 5.45,
        "Tiền xử lý tài liệu kiểu CamScanner (document_scanner.py)",
        [
            "Tự động đọc hướng xoay ảnh EXIF (exif_transpose) tránh ảnh chụp điện thoại bị nằm ngang.",
            "Tìm 4 góc khung giấy và biến đổi phối cảnh (perspective warp) để đưa tờ đơn về khung phẳng chuẩn.",
            "Tẩy bóng đổ nền cục bộ bằng ước lượng nền mờ kết hợp cân bằng tương phản Magic Color, giữ nguyên mực đỏ con dấu và mực xanh chữ ký.",
            "Bổ sung phát hiện mộc tròn hình học (circular contour fallback) giúp độ phát hiện mộc đỏ đạt 27/27 (100%) trên cả 3 tầng thử nghiệm.",
        ],
        accent=BLUE,
    )
    _add_card(
        s3, 6.80, 1.35, 5.95, 5.45,
        "Căn cột bảng điểm tự động theo đường kẻ dọc (_detect_transcript_vertical_gridlines)",
        [
            "Vấn đề cũ: trên bản in A4, cột Tên môn học hẹp và xuống 2–3 dòng khiến tỷ lệ cột mặc định bị lệch sang phải 1 cột (cột Tín chỉ đọc nhầm sang Điểm hệ 10).",
            "Giải pháp: dùng bộ lọc biên dọc Sobel X + mở hình thái dọc (MORPH_OPEN) trong trang đầu tiên để tìm chính xác 11 vạch chia 10 cột thực tế (v0..v10).",
            "Kết quả kiểm chứng trên 3 bảng điểm giấy quét từng trang (FTEST_028–030): hết hoàn toàn lỗi lệch cột tín chỉ; khớp mã môn 20/24, 29/30, 34/35; khớp điểm số 19/20 (95.0%), 25/26 (96.2%), 28/33 (84.8%).",
            "Không gây suy giảm trên ảnh cổng đào tạo: transcript_sample_046.png (35 môn VALID) và NguyenBachTung_Academic_Transcript.jpg (56 môn).",
        ],
        accent=NAVY,
    )
    _set_notes(
        s3,
        "[Nguyễn Bách Tùng — ~1 phút 15 giây]\n"
        "- Trình bày ngắn gọn 2 nâng cấp kỹ thuật chính trong tuần.\n"
        "- Nhấn mạnh lý do cần căn cột bằng đường kẻ dọc thực tế: bản in A4 có tên môn xuống nhiều dòng làm chiều rộng cột Tên môn hẹp hơn hẳn ảnh chụp màn hình desktop, nên dùng tỷ lệ cố định sẽ lệch cột Tín chỉ sang Điểm 10.\n"
        "- Sau khi căn theo 11 vạch kẻ dọc thực tế của OpenCV, cả 3 bảng điểm giấy quét từng trang đều đọc đúng cột tín chỉ (1–4) và khớp điểm 84.8%–96.2%, trong khi ảnh cổng sinh viên giữ nguyên độ chính xác.",
    )

    # ==================== SLIDE 4: PHƯƠNG PHÁP LUẬN 3 TẦNG THỰC NGHIỆM ====================
    s4 = prs.slides.add_slide(blank)
    _add_header(s4, "Phương pháp luận đánh giá: Phân tách minh bạch 3 tầng thực nghiệm", "Bảo toàn tính trung thực khoa học — tuyệt đối không tinh chỉnh ngược trên tập kiểm thử mù", 4)

    _add_card(
        s4, 0.55, 1.40, 3.85, 4.35,
        "Tầng 1: Kiểm thử mù tài liệu số\n(frozen_clean — N = 30)",
        [
            "30 hồ sơ mới hoàn toàn (BTEST_001–BTEST_030, seed 20261123).",
            "Loại trừ 100% 140 MSSV, 128 họ tên, 117 SĐT từ tập train/val và tập thực địa.",
            "Chạy đúng 1 lần duy nhất sau khi đóng băng 100% mã nguồn.",
            "Đại diện luồng sinh viên nộp file PDF/ảnh xuất trực tiếp.",
        ],
        accent=NAVY,
        title_size=13.5,
        body_size=11.5,
    )
    _add_card(
        s4, 4.74, 1.40, 3.85, 4.35,
        "Tầng 2: Kiểm thử mù mô phỏng quét\n(frozen_simscan — N = 30)",
        [
            "Từ chính 30 hồ sơ mới BTEST_001–030, áp nhiễu quét nhẹ có kiểm soát.",
            "Xoay lệch ±1.2° (đơn trang) / ±0.4° (bảng điểm), mờ quang học nhẹ, nhiễu hạt giấy và nén JPEG Q82.",
            "Chạy đúng 1 lần duy nhất trên pipeline đóng băng.",
            "Đo độ bền vững của hệ thống trước nhiễu máy scan/app scan chuẩn.",
        ],
        accent=BLUE,
        title_size=13.5,
        body_size=11.5,
    )
    _add_card(
        s4, 8.93, 1.40, 3.85, 4.35,
        "Tầng 3: Stress-test ảnh chụp tay\n(real_scanned — N = 30)",
        [
            "30 tờ giấy in thật chụp bằng camera điện thoại cầm tay (FTEST_001–030).",
            "Đã dùng phân tích lỗi để hoàn thiện bộ tiền xử lý nên nhóm chủ động chuyển sang vai trò Stress-Test / Error Analysis.",
            "Không gọi lại là tập mù để bảo đảm trung thực khoa học.",
            "Minh chứng định lượng khoảng cách miền khi chụp ảnh tay không chuẩn.",
        ],
        accent=ACCENT_AMBER,
        title_size=13.5,
        body_size=11.5,
    )

    banner = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.98), Inches(12.23), Inches(0.85))
    banner.fill.solid()
    banner.fill.fore_color.rgb = RGBColor(0xE8, 0xF0, 0xFE)
    banner.line.color.rgb = BLUE
    tbb = s4.shapes.add_textbox(Inches(0.75), Inches(6.10), Inches(11.8), Inches(0.62))
    tfb = tbb.text_frame
    tfb.word_wrap = True
    pb = tfb.paragraphs[0]
    pb.text = "Nguyên tắc kỷ luật dữ liệu: Trong suốt Tuần 7, nhóm KHÔNG huấn luyện lại trọng số YOLO hay VietOCR trên bất kỳ hồ sơ kiểm thử nào; toàn bộ kết quả Tầng 1 và Tầng 2 được chốt sau đúng 1 lần chạy duy nhất."
    pb.font.name = "Calibri"
    pb.font.size = Pt(12.5)
    pb.font.bold = True
    pb.font.color.rgb = NAVY
    _set_notes(
        s4,
        "[Nguyễn Hưng Nguyên — ~1 phút]\n"
        "- Giải thích rõ với Thầy lý do nhóm tách 3 tầng thực nghiệm: vì trong quá trình xử lý lỗi trên 30 ảnh chụp giấy FTEST_001–030, nhóm đã mở xem ảnh lỗi để cải tiến scanner và căn cột, nên bộ đó không còn là tập mù tuyệt đối nữa.\n"
        "- Để giữ đúng kỷ luật khoa học, nhóm đóng băng toàn bộ code và sinh bộ mới BTEST_001–030 (loại trừ 100% danh tính cũ), chạy đúng 1 lần duy nhất cho Tầng 1 (tài liệu số) và Tầng 2 (mô phỏng nhiễu quét), còn 30 tờ giấy thật giữ đúng vai trò Tầng 3 (khảo sát stress-test thực địa).",
    )

    # ==================== SLIDE 5: KẾT QUẢ KIỂM THỬ MÙ ĐỘC LẬP (BIỂU ĐỒ) ====================
    s5 = prs.slides.add_slide(blank)
    _add_header(s5, "Kết quả kiểm thử mù độc lập (Tầng 1 & Tầng 2) và so sánh 3 tầng", "Độ chính xác cấp trường ổn định dưới nhiễu quét nhẹ (75.14% → 73.86%), chữ ký & mộc đỏ đạt 100%", 5)

    if os.path.exists(CHART_FIELDS):
        s5.shapes.add_picture(CHART_FIELDS, Inches(0.45), Inches(1.25), width=Inches(8.55))

    _add_card(
        s5, 9.15, 1.25, 3.65, 5.55,
        "Điểm nhấn số liệu (1 lần chạy)",
        [
            "frozen_clean (Tầng 1): Thẩm định 20/30 (66.67%), cấp trường 529/704 (75.14%).",
            "frozen_simscan (Tầng 2): Thẩm định 18/30 (60.00%), cấp trường 520/704 (73.86%).",
            "Suy giảm dưới nhiễu quét nhẹ rất thấp: chỉ -1.28% ở cấp trường.",
            "Chữ ký & mộc đỏ đạt 27/27 (100%) trên cả 2 tầng mù.",
            "MSSV đạt 83.33% (clean) và 90.00% (simscan); SĐT đạt 85.19% ở cả 2 tầng.",
            "Cả 2 tầng đều có 1 ca FAR (BTEST_011) sẽ phân tích ở Slide 7.",
        ],
        accent=NAVY,
        title_size=13.5,
        body_size=11.5,
    )
    _set_notes(
        s5,
        "[Nguyễn Hưng Nguyên — ~1 phút 15 giây]\n"
        "- Chỉ vào biểu đồ so sánh 8 trường dữ liệu trên cả 3 tầng.\n"
        "- Nhấn mạnh hai cột xanh đậm (Tầng 1 tài liệu số) và xanh vừa (Tầng 2 mô phỏng quét): độ chính xác gần như tương đương nhau (75.14% vs 73.86%, chỉ lệch 1.28%), chữ ký và mộc đỏ giữ 100%.\n"
        "- Điều này chứng minh pipeline đóng băng hoạt động ổn định khi đầu vào là tài liệu số hoặc bản quét chuẩn có nhiễu nhẹ.",
    )

    # ==================== SLIDE 6: KHẢO SÁT KHOẢNG CÁCH MIỀN & QUY CHUẨN ĐẦU VÀO ====================
    s6 = prs.slides.add_slide(blank)
    _add_header(s6, "Phân tích khoảng cách miền (Tầng 3) và phạm vi triển khai chuẩn", "Biến giới hạn của ảnh chụp camera cầm tay thành khuyến nghị quy trình vận hành thực tế", 6)

    if os.path.exists(CHART_TIERS):
        s6.shapes.add_picture(CHART_TIERS, Inches(0.55), Inches(1.35), width=Inches(6.35))

    _add_card(
        s6, 7.15, 1.35, 5.65, 2.55,
        "Kết quả thực địa trên 30 ảnh chụp tay (real_scanned)",
        [
            "Thẩm định trước HITL tăng từ 2/30 (camera thô) lên 8/30 (26.67%) sau khi bật scanner nội bộ; FAR vẫn giữ 0/2 (0.00%).",
            "Chính xác cấp trường 376/721 (52.15%): Mộc đỏ 27/27 (100%), Họ tên 25/30 (83.33%), MSSV 22/30 (73.33%).",
            "Nguyên nhân suy giảm chính: bóng đổ, cong giấy và 3 bảng điểm đa trang ghép dọc chưa qua scan từng trang.",
        ],
        accent=ACCENT_AMBER,
        title_size=13.5,
        body_size=11.5,
    )
    _add_card(
        s6, 7.15, 4.15, 5.65, 2.65,
        "Phạm vi triển khai chuẩn khuyến nghị cho Phòng Đào tạo",
        [
            "Đơn học vụ giấy (T01–T09): khuyến nghị quét bằng máy scan văn phòng hoặc app CamScanner / Adobe Scan trước khi tải lên.",
            "Bảng điểm học tập (T10): khuyến nghị nộp trực tiếp file PDF hoặc ảnh xuất từ cổng thông tin sinh viên.",
            "Cơ chế hậu kiểm HITL: luôn hỗ trợ chuyên viên rà soát nhanh và tái thẩm định tức thì để đạt 100% độ chính xác pháp lý.",
        ],
        accent=ACCENT_GREEN,
        title_size=13.5,
        body_size=11.5,
    )
    _set_notes(
        s6,
        "[Nguyễn Hưng Nguyên — ~1 phút]\n"
        "- Trình bày thẳng thắn kết quả trên 30 ảnh chụp camera cầm tay: chỉ đạt 8/30 trước HITL và 52.15% cấp trường, thấp hơn rõ rệt so với Tầng 1 và Tầng 2.\n"
        "- Tuy nhiên, FAR vẫn là 0.00% (không bỏ lọt vi phạm) và mộc đỏ đạt 100%.\n"
        "- Từ bằng chứng định lượng này, nhóm rút ra khuyến nghị triển khai rất rõ ràng: hệ thống tối ưu cho bản scan chuẩn và file xuất từ cổng sinh viên, không khuyến khích chụp tay tùy tiện dính mặt bàn và bóng đổ.",
    )

    # ==================== SLIDE 7: RULE ENGINE 60 CA BIÊN & PHÂN TÍCH CA BTEST_011 ====================
    s7 = prs.slides.add_slide(blank)
    _add_header(s7, "Kiểm soát an toàn quy chế (Rule Engine) và phân tích ca lỗi BTEST_011", "Tách bạch rõ FAR của riêng tầng luật nghiệp vụ (0.00%) với FAR đầu-cuối khi OCR bỏ sót trường", 7)

    _add_card(
        s7, 0.55, 1.35, 5.95, 5.45,
        "Tái xác minh Rule Engine độc lập (60 ca biên)",
        [
            "Bộ kiểm thử độc lập: pipeline/test_rule_engine_boundary.py (60 kịch bản biên: điểm sát ngưỡng, môn trùng, sai mã môn, thiếu chữ ký/mộc, tên trường lịch sử).",
            "Kết quả khớp kỳ vọng: 60 / 60 ca (100.00%).",
            "Tỷ lệ chấp thuận sai (FAR): 0.00% (0 / 42 ca vi phạm bị lọt).",
            "Tỷ lệ từ chối sai (FRR): 0.00% (0 / 18 ca chuẩn bị bác bỏ oan).",
            "Tỷ lệ kích hoạt cờ kiểm tra thủ công (HITL Escalation): 42 / 60 (70.0% — 100% các ca vi phạm đều chuyển HITL).",
        ],
        accent=ACCENT_GREEN,
    )
    _add_card(
        s7, 6.80, 1.35, 5.95, 5.45,
        "Phân tích trung thực 1 ca FAR đầu-cuối (BTEST_011)",
        [
            "Trong 2 ca cố tình gài lỗi của Blind Hold-Out v2: BTEST_020 (MSSV 7 chữ số) bị chặn chính xác INVALID; nhưng BTEST_011 (T04_CHUYEN_DIEM, gài SĐT 8 số '09165421' kỳ vọng WARNING) bị trả VALID (FAR đầu-cuối = 1/2).",
            "Nguyên nhân gốc rễ: tầng OCR bỏ sót không trích xuất được chuỗi SĐT (SDT = ''), nên luật R1A kiểm tra định dạng SĐT không có đầu vào để kích hoạt.",
            "Kỷ luật khoa học: nhóm giữ nguyên kết quả 1 lần chạy này, KHÔNG sửa code ngược theo BTEST_011 để tránh làm hỏng tính mù của tập kiểm thử.",
            "Bài học hệ thống: khẳng định vai trò bắt buộc của bước rà soát HITL khi trường liên hệ để trống, và là căn cứ rõ ràng để thảo luận trong mục Error Analysis.",
        ],
        accent=ACCENT_AMBER,
    )
    _set_notes(
        s7,
        "[Nguyễn Bách Tùng — ~1 phút 15 giây]\n"
        "- Chủ động giải trình ca FAR 1/2 trên tập mù mới TRƯỚC khi Thầy hỏi, thể hiện sự trung thực và hiểu sâu hệ thống.\n"
        "- Phân biệt rõ: Rule Engine khi nhận đúng đầu vào đạt 0.00% FAR (60/60 ca biên). Ca lọt ở BTEST_011 xuất phát từ việc OCR bỏ trống trường SĐT trên mẫu T04, làm luật kiểm tra độ dài SĐT không chạy.\n"
        "- Nhấn mạnh: nhóm cố tình không vá code rồi chạy lại trên BTEST_001–030 để giữ nguyên giá trị kiểm thử mù, và xin ý kiến Thầy về cách báo cáo tách bạch hai chỉ số FAR này.",
    )

    # ==================== SLIDE 8: THIẾT KẾ THỰC NGHIỆM BẤM GIỜ HITL ====================
    s8 = prs.slides.add_slide(blank)
    _add_header(s8, "Thiết kế thực nghiệm bấm giờ HITL công bằng (Tuần 8)", "Đo lường khách quan thời gian tiết kiệm và độ chính xác sau hậu kiểm có log thô", 8)

    _add_card(
        s8, 0.55, 1.35, 5.95, 5.45,
        "Kịch bản đối chứng chéo (hitl_trial_schedule.csv)",
        [
            "Quy mô: 90 lượt xử lý hồ sơ cho N = 3 người tham gia độc lập (P01, P02, P03 — không phải thành viên phát triển).",
            "Phân tách cân bằng 2 tập SET_A (15 hồ sơ) và SET_B (15 hồ sơ), phủ đủ cả 10 nhóm biểu mẫu T01–T10.",
            "Thiết kế đảo thứ tự (crossover): P01 làm MANUAL trước rồi AI_HITL; P02 làm AI_HITL trước rồi MANUAL để triệt tiêu hiệu ứng học thuộc.",
            "Cung cấp tài liệu hướng dẫn thao tác chuẩn trước khi bấm giờ chính thức.",
        ],
        accent=NAVY,
    )
    _add_card(
        s8, 6.80, 1.35, 5.95, 5.45,
        "Các thành phần log thời gian thu thập từng lượt",
        [
            "Thời gian tải ảnh và khởi chạy suy luận AI (Latency).",
            "Thời gian rà soát bằng mắt (Verification Cost) ngay cả khi không cần sửa ô nào.",
            "Số ô thực tế phải chỉnh sửa và thời gian hiệu chỉnh + tái thẩm định Rule Engine.",
            "Đối chiếu kết quả phán quyết cuối cùng của người dùng với đáp án chuẩn (Ground Truth) để đo độ chính xác sau HITL và tỷ lệ tiết kiệm thời gian (trung vị & trung bình).",
        ],
        accent=BLUE,
    )
    _set_notes(
        s8,
        "[Trần Cẩm Long — ~1 phút]\n"
        "- Trình bày chi tiết thiết kế thực nghiệm bấm giờ HITL đã chuẩn bị xong trong file hitl_trial_schedule.csv.\n"
        "- Nhấn mạnh cách chống thiên lệch (bias): mời 3 người độc lập, chia 2 tập SET_A / SET_B và đảo thứ tự làm thủ công vs có AI hỗ trợ, ghi nhận đầy đủ log từng bước để thay thế hoàn toàn các con số ước lượng trước đây.",
    )

    # ==================== SLIDE 9: KẾ HOẠCH TUẦN 8 & XIN Ý KIẾN GVHD ====================
    s9 = prs.slides.add_slide(blank)
    _add_header(s9, "Kế hoạch dự kiến Tuần 8 và nội dung xin ý kiến GVHD", "Hoàn thiện bằng chứng thực nghiệm vận hành và sẵn sàng diễn tập nghiệm thu", 9)

    _add_card(
        s9, 0.55, 1.35, 6.35, 5.45,
        "Kế hoạch triển khai Tuần 8",
        [
            "1. Thực nghiệm bấm giờ HITL có log thô: chạy đủ 90 lượt đo với N >= 3 người độc lập theo hitl_trial_schedule.csv, xuất bảng thống kê thời gian tiết kiệm và độ chính xác sau HITL.",
            "2. Đối chứng thực địa bằng app CamScanner (0 chi phí in mới): tận dụng chính 30 tờ giấy đã in sẵn, quét lại bằng app CamScanner/Adobe Scan để so sánh định lượng 3 mức đầu vào (camera thô → scanner nội bộ → app CamScanner chuẩn).",
            "3. Cập nhật Dashboard Web & diễn tập demo: đồng bộ 9 bảng CSV mới nhất và kết quả bấm giờ lên Tab 4 của app.py; đo độ trễ trên máy văn phòng CPU-only qua run_app.bat và diễn tập kịch bản trình diễn.",
        ],
        accent=NAVY,
    )
    _add_card(
        s9, 7.15, 1.35, 5.65, 5.45,
        "2 nội dung kính xin ý kiến TS. Bùi Mạnh Quân",
        [
            "1. Xác nhận cách phân tách 3 tầng thực nghiệm trong báo cáo cuối: (1) kiểm thử mù tài liệu số (30 hồ sơ mới), (2) kiểm thử mù mô phỏng nhiễu quét (30 hồ sơ mới), và (3) khảo sát stress-test thực địa (30 ảnh chụp giấy).",
            "2. Xác nhận cách trình bày tách bạch giữa FAR độc lập của tầng Rule Engine (0.00% trên 60 ca biên) với FAR đầu-cuối (1/2 trên BTEST_011 do OCR bỏ sót SĐT) để bảo đảm tính minh bạch học thuật.",
        ],
        accent=BLUE,
    )
    _set_notes(
        s9,
        "[Trần Cẩm Long — ~1 phút]\n"
        "- Tóm tắt 3 việc trọng tâm của Tuần 8: bấm giờ HITL thật, quét lại 30 tờ giấy cũ bằng app CamScanner để có mốc đối chứng 0 đồng chi phí, và cập nhật dashboard + đo CPU-only.\n"
        "- Nêu rõ 2 câu hỏi ngắn gọn để xin ý kiến định hướng trực tiếp của Thầy Quân.",
    )

    # ==================== SLIDE 10: CẢM ƠN & Q&A ====================
    s10 = prs.slides.add_slide(blank)
    _set_bg(s10, NAVY)
    tb10 = s10.shapes.add_textbox(Inches(1.0), Inches(2.35), Inches(11.3), Inches(2.2))
    tf10 = tb10.text_frame
    tf10.word_wrap = True
    p10 = tf10.paragraphs[0]
    p10.text = "Cảm ơn Thầy đã lắng nghe!"
    p10.alignment = PP_ALIGN.CENTER
    p10.font.name = "Calibri"
    p10.font.size = Pt(40)
    p10.font.bold = True
    p10.font.color.rgb = WHITE

    p10b = tf10.add_paragraph()
    p10b.text = "Nhóm kính mong nhận được ý kiến nhận xét và định hướng của TS. Bùi Mạnh Quân cho Tuần 8."
    p10b.alignment = PP_ALIGN.CENTER
    p10b.font.name = "Calibri"
    p10b.font.size = Pt(18)
    p10b.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)
    p10b.space_before = Pt(14)

    p10c = tf10.add_paragraph()
    p10c.text = "Nguyễn Bách Tùng (23110166)  •  Nguyễn Hưng Nguyên (23110035)  •  Trần Cẩm Long (23110122)"
    p10c.alignment = PP_ALIGN.CENTER
    p10c.font.name = "Calibri"
    p10c.font.size = Pt(14)
    p10c.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    p10c.space_before = Pt(28)

    _set_notes(
        s10,
        "[Trần Cẩm Long / Cả nhóm]\n"
        "- Cảm ơn Thầy và mời Thầy đặt câu hỏi.\n"
        "- Tham khảo Phần 4 trong file Kich_Ban_Thuyet_Trinh_Tuan_7_TLCN.docx để trả lời 6 câu hỏi phản biện dự kiến.",
    )

    prs.save(output_path)
    print(f"✅ Đã xuất thành công Slide PowerPoint tại: {output_path}")


def build_docx(df_clean, df_sim, df_real, output_path=OUT_DOCX):
    doc = Document()

    # Cấu hình font mặc định
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = DocxPt(11)

    NAVY = DocxRGB(0x1B, 0x36, 0x5D)
    BLUE = DocxRGB(0x2E, 0x75, 0xB6)

    def _add_h1(text):
        p = doc.add_heading(text, level=1)
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.color.rgb = NAVY
        return p

    def _add_h2(text):
        p = doc.add_heading(text, level=2)
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.color.rgb = BLUE
        return p

    # Tiêu đề tài liệu
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = title.add_run("KỊCH BẢN THUYẾT TRÌNH VÀ TÀI LIỆU BÁO CÁO TUẦN 7\n")
    rt.bold = True
    rt.font.size = DocxPt(16)
    rt.font.color.rgb = NAVY
    rs = title.add_run(
        "Đề tài: Xây dựng hệ thống nhận dạng, trích xuất và kiểm tra tính hợp lệ thông tin từ đơn học vụ và bảng điểm sinh viên bằng học sâu\n"
        "GVHD: TS. Bùi Mạnh Quân  |  Nhóm SV: Nguyễn Bách Tùng (23110166), Nguyễn Hưng Nguyên (23110035), Trần Cẩm Long (23110122)"
    )
    rs.font.size = DocxPt(10.5)

    # PHẦN 1: PHÂN CÔNG TRÌNH BÀY
    _add_h1("1. Phân công trình bày và phân bổ thời lượng (dự kiến 8–10 phút)")
    t_role = doc.add_table(rows=4, cols=4)
    t_role.style = "Table Grid"
    t_role.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers_r = ["Thành viên", "Slide phụ trách", "Thời lượng", "Nội dung cốt lõi cần nắm chắc"]
    for i, h in enumerate(headers_r):
        cell = t_role.rows[0].cells[i]
        cell.text = h
        cell.paragraphs[0].runs[0].bold = True
    roles_data = [
        ("Nguyễn Bách Tùng (Nhóm trưởng)", "Slide 1, 2, 3, 7", "~3.5 phút", "Mở đầu, tổng quan Tuần 7, nâng cấp scanner + căn cột cv2, giải trình Rule Engine 60 ca biên vs ca FAR BTEST_011."),
        ("Nguyễn Hưng Nguyên", "Slide 4, 5, 6", "~3.5 phút", "Phương pháp luận 3 tầng chống rò rỉ tập mù, kết quả kiểm thử mù (frozen_clean & frozen_simscan), phân tích khoảng cách miền Tầng 3 và quy chuẩn đầu vào."),
        ("Trần Cẩm Long", "Slide 8, 9, 10", "~2.5 phút", "Kịch bản bấm giờ HITL đối chứng chéo (90 lượt), kế hoạch Tuần 8, chốt 2 câu hỏi xin ý kiến GVHD và kết thúc."),
    ]
    for r_i, row_vals in enumerate(roles_data, start=1):
        for c_i, val in enumerate(row_vals):
            t_role.rows[r_i].cells[c_i].text = val

    # PHẦN 2: LỜI THOẠI CHI TIẾT TỪNG SLIDE
    _add_h1("2. Kịch bản lời thoại chi tiết từng slide (Slide 1 – Slide 10)")

    scripts = [
        (
            "Slide 1 — Trang bìa (Nguyễn Bách Tùng — ~30 giây)",
            "“Em chào Thầy Quân ạ. Hôm nay nhóm em gồm Nguyễn Bách Tùng, Nguyễn Hưng Nguyên và Trần Cẩm Long xin phép báo cáo tiến độ Tuần 7 của đề tài. Trọng tâm tuần này gồm 3 nội dung chính: (1) nâng cấp tầng tiền xử lý scan và căn cột bảng điểm tự động bằng OpenCV, (2) đóng băng mã nguồn và chạy kiểm thử mù độc lập 1 lần duy nhất tách bạch 3 tầng thực nghiệm, và (3) hoàn thiện kịch bản bấm giờ HITL công bằng cho Tuần 8.”",
        ),
        (
            "Slide 2 — Tổng quan tiến độ Tuần 7 (Nguyễn Bách Tùng — ~45 giây)",
            "“Bám sát kế hoạch Tuần 7 đã báo cáo ở Tuần 6, nhóm đã hoàn thành 4/5 hạng mục trọng tâm: đã đóng băng pipeline và chạy kiểm thử mù mới trên 30 hồ sơ hoàn toàn độc lập; nâng cấp tiền xử lý tài liệu kiểu CamScanner và căn cột bảng điểm; khảo sát stress-test trên 30 ảnh chụp giấy cầm tay; và tái xác minh bộ 60 ca biên của Rule Engine. Riêng hạng mục bấm giờ HITL đã hoàn tất lịch đối chứng chéo 90 lượt để sang Tuần 8 mời người đo thực tế.”",
        ),
        (
            "Slide 3 — Nâng cấp kỹ thuật: Auto Document Scanner và căn cột bảng điểm cv2 (Nguyễn Bách Tùng — ~1 phút 15 giây)",
            "“Về kỹ thuật, nhóm tập trung xử lý 2 điểm yếu lớn của ảnh chụp giấy. Thứ nhất, ở document_scanner.py, nhóm bổ sung xoay EXIF tự động, tìm 4 góc giấy, nắn phẳng phối cảnh, tẩy bóng đổ Magic Color và nhận diện mộc tròn hình học — giúp phát hiện mộc đỏ đạt 27/27 (100%) trên cả 3 tầng. Thứ hai, đối với bảng điểm T10, trước đây bản in A4 có cột Tên môn hẹp và xuống 2–3 dòng khiến tỷ lệ cột mặc định bị lệch sang phải 1 cột làm cột Tín chỉ đọc nhầm sang Điểm 10. Nhóm đã viết thuật toán tìm 11 đường kẻ dọc thực tế bằng Sobel X kết hợp mở hình thái dọc. Kiểm chứng trên 3 bảng điểm giấy quét từng trang (FTEST_028–030) đã hết lỗi lệch cột, đạt khớp mã môn 20/24, 29/30, 34/35 và khớp điểm số 84.8% đến 96.2%, đồng thời giữ 0% suy giảm trên ảnh chuẩn cổng đào tạo.”",
        ),
        (
            "Slide 4 — Phương pháp luận đánh giá 3 tầng thực nghiệm (Nguyễn Hưng Nguyên — ~1 phút)",
            "“Về phương pháp đánh giá, trong quá trình xử lý lỗi trên 30 tờ giấy chụp thật FTEST_001–030, nhóm nhận thấy mình đã mở xem ảnh lỗi để cải tiến tiền xử lý nên bộ 30 ảnh này không còn là tập mù tuyệt đối nữa. Để giữ nghiêm tính trung thực khoa học và tuyệt đối không tinh chỉnh ngược theo tập test, nhóm đóng băng 100% mã nguồn pipeline và tách đánh giá thành 3 tầng: Tầng 1 là kiểm thử mù tài liệu số (30 hồ sơ mới hoàn toàn BTEST_001–030, seed 20261123, loại trừ 100% 140 MSSV, 128 họ tên, 117 SĐT cũ, chạy đúng 1 lần); Tầng 2 là kiểm thử mù mô phỏng nhiễu quét nhẹ trên chính 30 hồ sơ mới đó (cũng chạy đúng 1 lần); và Tầng 3 giữ nguyên 30 tờ giấy chụp thật với đúng vai trò là tập khảo sát stress-test thực địa. Trong suốt Tuần 7, nhóm không hề huấn luyện lại trọng số YOLO hay VietOCR trên dữ liệu kiểm thử.”",
        ),
        (
            "Slide 5 — Kết quả kiểm thử mù độc lập Tầng 1 & Tầng 2 (Nguyễn Hưng Nguyên — ~1 phút 15 giây)",
            "“Trên biểu đồ so sánh 8 trường dữ liệu, có thể thấy hai tầng kiểm thử mù cho kết quả rất ổn định. Ở Tầng 1 (tài liệu số frozen_clean), thẩm định trước HITL đạt 20/30 (66.67%), độ chính xác cấp trường tổng hợp đạt 529/704 (75.14%), chữ ký và mộc đỏ đạt 27/27 (100%). Khi chuyển sang Tầng 2 (mô phỏng nhiễu quét nhẹ frozen_simscan có xoay nghiêng, nhiễu hạt giấy và nén JPEG), thẩm định đạt 18/30 (60.00%) và độ chính xác cấp trường đạt 520/704 (73.86%) — chỉ giảm 1.28% so với ảnh sạch, riêng MSSV đạt 90% và chữ ký, mộc đỏ giữ vững 100%.”",
        ),
        (
            "Slide 6 — Phân tích khoảng cách miền Tầng 3 và quy chuẩn đầu vào (Nguyễn Hưng Nguyên — ~1 phút)",
            "“Ngược lại, khi nhìn sang cột màu cam của Tầng 3 (30 ảnh chụp camera cầm tay), dù bộ tiền xử lý đã giúp thẩm định trước HITL tăng từ 2/30 lên 8/30 (26.67%), FAR vẫn giữ 0.00% và mộc đỏ đạt 100%, nhưng độ chính xác cấp trường chỉ đạt 52.15%. Nguyên nhân chính là bóng đổ, cong giấy và 3 bảng điểm đa trang ghép dọc chưa qua quét từng trang. Từ bằng chứng định lượng này, nhóm xác định rõ phạm vi triển khai chuẩn để khuyến nghị cho Phòng Đào tạo: với đơn giấy nên quét qua máy scan văn phòng hoặc app CamScanner, với bảng điểm nên nộp trực tiếp file xuất từ cổng sinh viên, và luôn đi kèm bước hậu kiểm HITL.”",
        ),
        (
            "Slide 7 — Rule Engine 60 ca biên và phân tích ca lỗi BTEST_011 (Nguyễn Bách Tùng — ~1 phút 15 giây)",
            "“Về kiểm soát an toàn quy chế, nhóm tái xác minh bộ 60 ca biên độc lập của Rule Engine và giữ vững kết quả tuyệt đối: 60/60 ca đúng, FAR = 0.00% (0/42 ca vi phạm bị lọt), FRR = 0.00%. Tuy nhiên, trên tập kiểm thử mù mới BTEST_001–030, nhóm xin báo cáo thẳng một ca lọt lỗi đầu-cuối: trong 2 ca cố tình gài lỗi, BTEST_020 (MSSV 7 số) bị chặn đúng INVALID, nhưng BTEST_011 (mẫu T04 gài SĐT 8 số kỳ vọng WARNING) lại bị trả VALID, dẫn đến FAR đầu-cuối là 1/2. Nguyên nhân gốc rễ là tầng OCR không trích xuất được chuỗi SĐT (trả về rỗng) nên luật kiểm tra định dạng SĐT chưa kích hoạt. Nhóm cố tình giữ nguyên kết quả này, không vá code rồi chạy lại để bảo toàn kỷ luật kiểm thử mù, đồng thời xem đây là bằng chứng thực tế nhấn mạnh vai trò bắt buộc của bước rà soát HITL khi trường liên hệ để trống.”",
        ),
        (
            "Slide 8 — Thiết kế thực nghiệm bấm giờ HITL công bằng (Trần Cẩm Long — ~1 phút)",
            "“Để đo lường khách quan thời gian tiết kiệm và khắc phục hạn chế thiếu log thô ở các tuần trước, nhóm đã hoàn tất lịch đối chứng chéo hitl_trial_schedule.csv gồm 90 lượt đo cho 3 người tham gia độc lập không thuộc nhóm phát triển. Mỗi người xử lý 30 hồ sơ chia đều 2 tập SET_A và SET_B đủ 10 biểu mẫu, đồng thời đảo thứ tự làm thủ công và làm có AI hỗ trợ giữa các người chơi để chống hiệu ứng học thuộc. Mỗi lượt đều ghi log tách bạch thời gian tải ảnh, suy luận AI, rà soát bằng mắt, sửa ô và xác nhận.”",
        ),
        (
            "Slide 9 & 10 — Kế hoạch Tuần 8 và xin ý kiến GVHD (Trần Cẩm Long — ~1 phút)",
            "“Trong Tuần 8, nhóm tập trung 3 đầu việc: (1) chạy bấm giờ thực tế đủ 90 lượt HITL có log thô, (2) tận dụng chính 30 tờ giấy đã in sẵn quét lại bằng app CamScanner trên điện thoại (không phát sinh chi phí in mới) để đối chứng định lượng 3 mức chất lượng đầu vào, và (3) cập nhật toàn bộ số liệu mới lên Tab 4 của web app.py, đo độ trễ trên máy văn phòng chỉ dùng CPU và diễn tập demo. Cuối cùng, nhóm kính xin Thầy góp ý về 2 điểm: cách phân tách 3 tầng thực nghiệm trong báo cáo cuối và cách trình bày tách bạch giữa FAR độc lập của Rule Engine với FAR đầu-cuối trên tập mù. Em cảm ơn Thầy đã lắng nghe ạ!”",
        ),
    ]

    for heading, body in scripts:
        _add_h2(heading)
        p = doc.add_paragraph(body)
        p.paragraph_format.space_after = DocxPt(6)

    # Chèn 2 biểu đồ minh họa vào Word
    _add_h1("3. Bảng số liệu chuẩn và biểu đồ tra cứu nhanh khi Thầy hỏi")
    if os.path.exists(CHART_FIELDS):
        doc.add_picture(CHART_FIELDS, width=DocxInches(6.2))
    if os.path.exists(CHART_TIERS):
        doc.add_picture(CHART_TIERS, width=DocxInches(4.8))

    t_sum = doc.add_table(rows=11, cols=4)
    t_sum.style = "Table Grid"
    t_sum.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["Chỉ số đánh giá (N = 30/tầng)", "Tầng 1: frozen_clean", "Tầng 2: frozen_simscan", "Tầng 3: real_scanned"]):
        c = t_sum.rows[0].cells[i]
        c.text = h
        c.paragraphs[0].runs[0].bold = True

    def _fmt(df, key):
        row = df.loc[df["Ma_Truong"] == key]
        if row.empty:
            return "-"
        return f"{row['So_Dung_Tren_Tong'].iloc[0]} ({row['Exact_Match_%'].iloc[0]:.2f}%)"

    sum_rows = [
        ("Thẩm định đúng trước HITL", "20 / 30 (66.67%)", "18 / 30 (60.00%)", "8 / 30 (26.67%)"),
        ("Chính xác cấp trường tổng hợp", _fmt(df_clean, "OVERALL"), _fmt(df_sim, "OVERALL"), _fmt(df_real, "OVERALL")),
        ("Tỷ lệ chấp thuận sai (FAR đầu-cuối)", "1 / 2 (50.00%)", "1 / 2 (50.00%)", "0 / 2 (0.00%)"),
        ("Tỷ lệ báo nhầm / từ chối sai (FRR)", "9 / 28 (32.14%)", "11 / 28 (39.29%)", "22 / 28 (78.57%)"),
        ("Mã số sinh viên (MSSV)", _fmt(df_clean, "student_id"), _fmt(df_sim, "student_id"), _fmt(df_real, "student_id")),
        ("Họ và tên sinh viên", _fmt(df_clean, "student_name"), _fmt(df_sim, "student_name"), _fmt(df_real, "student_name")),
        ("Số điện thoại liên hệ", _fmt(df_clean, "phone"), _fmt(df_sim, "phone"), _fmt(df_real, "phone")),
        ("Mã học phần", _fmt(df_clean, "course_code"), _fmt(df_sim, "course_code"), _fmt(df_real, "course_code")),
        ("Điểm số học phần (thang 10)", _fmt(df_clean, "score"), _fmt(df_sim, "score"), _fmt(df_real, "score")),
        ("Chữ ký / Mộc đỏ (Presence)", "27/27 (100%) / 27/27 (100%)", "27/27 (100%) / 27/27 (100%)", "19/27 (70.37%) / 27/27 (100%)"),
    ]
    for r_i, vals in enumerate(sum_rows, start=1):
        for c_i, v in enumerate(vals):
            t_sum.rows[r_i].cells[c_i].text = v

    # PHẦN 4: 6 CÂU HỎI PHẢN BIỆN DỰ KIẾN
    _add_h1("4. Dự kiến 6 câu hỏi phản biện của GVHD và gợi ý trả lời chuẩn mực")
    qa_list = [
        (
            "Câu 1: Tại sao ảnh chụp thực tế chỉ đạt 8/30 (26.67%)? Như vậy hệ thống có dùng được ngoài thực tế không?",
            "Trả lời: Dạ, kết quả 8/30 là trên ảnh chụp camera cầm tay trực tiếp có bóng đổ, cong giấy và 3 bảng điểm đa trang ghép dọc chưa quét từng trang. Tuy nhiên trên bản quét/mô phỏng quét chuẩn (Tầng 1 & 2), hệ thống đạt 73.86%–75.14% cấp trường và 100% phát hiện chữ ký/mộc đỏ; riêng 3 bảng điểm giấy khi quét từng trang bằng scanner nội bộ đạt 84.8%–96.2% khớp điểm. Vì vậy hệ thống hoàn toàn khả thi khi áp dụng đúng quy chuẩn đầu vào thực tế tại Phòng Đào tạo (quét đơn giấy bằng máy scan/app CamScanner và nộp file xuất trực tiếp cho bảng điểm), kết hợp bước rà soát HITL.",
        ),
        (
            "Câu 2: Tại sao trên tập Blind Test mới lại có FAR = 1/2 (50%), mâu thuẫn với Rule Engine FAR = 0.00%?",
            "Trả lời: Dạ, hai chỉ số này đo ở hai tầng khác nhau. Ở tầng Rule Engine độc lập (60 ca biên), khi có đủ dữ liệu đầu vào thì 0/42 ca vi phạm bị lọt (FAR = 0.00%). Còn ở tập Blind Test đầu-cuối, mẫu số ca vi phạm chỉ có 2 ca (BTEST_011 và BTEST_020): BTEST_020 (MSSV 7 số) bị chặn đúng INVALID, còn BTEST_011 (gài SĐT 8 số trên mẫu T04) bị lọt vì tầng OCR không đọc được chuỗi SĐT (trả về rỗng) nên luật R1A kiểm tra định dạng SĐT không kích hoạt. Do mẫu số nhỏ (n = 2) nên 1 ca khiến tỷ lệ thành 50%, và nhóm báo cáo trung thực thay vì sửa code rồi chạy lại.",
        ),
        (
            "Câu 3: Tại sao không sửa luôn lỗi OCR bỏ sót SĐT trên BTEST_011 rồi chạy lại cho đẹp số?",
            "Trả lời: Dạ, nếu sửa code dựa trên lỗi của BTEST_011 rồi chạy lại trên chính bộ BTEST_001–030 thì bộ đó sẽ mất tính kiểm thử mù (rò rỉ tập test). Nhóm chấp nhận giữ nguyên kết quả 1 lần chạy trung thực và đưa phân tích lỗi này vào phần hướng cải thiện tương lai (bổ sung luật cảnh báo thiếu SĐT bắt buộc ở mẫu T04).",
        ),
        (
            "Câu 4: Tại sao tập Blind Test v2 (BTEST_001–030) không in ra giấy chụp lại mà dùng file số và mô phỏng scan?",
            "Trả lời: Dạ, do hạn chế chi phí in ấn lại thêm 30–40 tờ màu, nhóm chủ động đặt đúng tên bản chất từng tập để không đánh tráo khái niệm: Tầng 1 là Born-Digital Blind Test, Tầng 2 là Simulated-Scan Blind Test, còn dữ liệu giấy in thật đã có sẵn 30 tờ (Tầng 3). Ở Tuần 8 nhóm sẽ quét lại chính 30 tờ giấy đã in sẵn đó bằng app CamScanner trên điện thoại (0 đồng chi phí in thêm) để có thêm mốc đối chứng thực địa.",
        ),
        (
            "Câu 5: Làm sao chứng minh 30 hồ sơ BTEST_001–030 không bị rò rỉ với dữ liệu huấn luyện?",
            "Trả lời: Dạ, script run_frozen_blind_test_v2.py dùng seed mới hoàn toàn (20261123) và nạp danh sách loại trừ toàn bộ 140 MSSV, 128 họ tên, 117 SĐT từ print_dataset_100, dataset_ocr và cả tập thực địa final_blind_test_30 trước khi sinh. Đồng thời mã nguồn và trọng số YOLO/VietOCR đều được đóng băng trước khi chạy.",
        ),
        (
            "Câu 6: Khi nào nhóm có số liệu bấm giờ HITL thật có log thô?",
            "Trả lời: Dạ, nhóm đã hoàn tất lịch đối chứng chéo hitl_trial_schedule.csv gồm 90 lượt cho 3 người tham gia độc lập (đảo thứ tự MANUAL và AI_HITL trên SET_A/SET_B) và sẽ tiến hành bấm giờ thu log thô ngay đầu Tuần 8 để báo cáo trong buổi kế tiếp ạ.",
        ),
    ]
    for q, a in qa_list:
        _add_h2(q)
        p = doc.add_paragraph(a)
        p.paragraph_format.space_after = DocxPt(5)

    doc.save(output_path)
    print(f"✅ Đã xuất thành công Kịch bản thuyết trình Word tại: {output_path}")


def main():
    df_clean, df_sim, df_real = load_verified_metrics()
    generate_charts(df_clean, df_sim, df_real)
    build_pptx(OUT_PPTX)
    build_docx(df_clean, df_sim, df_real, OUT_DOCX)

    if os.path.exists(DEMO_DIR):
        for src in [OUT_PPTX, OUT_DOCX]:
            shutil.copy2(src, os.path.join(DEMO_DIR, os.path.basename(src)))
        demo_art = os.path.join(DEMO_DIR, "HCMUTE_YOLOv11_Domain_Adaptation_Artifacts_v2")
        if os.path.exists(demo_art):
            for ch in [CHART_FIELDS, CHART_TIERS]:
                shutil.copy2(ch, os.path.join(demo_art, os.path.basename(ch)))
        print(f"✅ Đã đồng bộ Slide, Kịch bản Word và biểu đồ sang: {DEMO_DIR}")


if __name__ == "__main__":
    main()
