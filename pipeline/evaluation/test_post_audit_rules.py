# -*- coding: utf-8 -*-
"""
Bộ kiểm thử đơn vị bổ sung cho các luật Hậu kiểm (Post-Audit Rules v2.7):
  - [R34]: Thiếu SĐT trên đủ 8/8 biểu mẫu có in ô SĐT (T01, T03, T04, T05, T06, T07, T08, T09) -> WARNING + HITL
  - T02_HOC_2CTDT không in ô SĐT trên tờ đơn -> KHÔNG cảnh báo R34
  - [R4C]: Thiếu điểm hoặc thiếu mã môn trên 2 đơn chuyển điểm (T04, T07) -> WARNING + HITL
  - [R4D]: Mã học phần suy luận từ Knowledge Base (KB_INFERRED, không có bbox OCR trực tiếp) -> WARNING + HITL; xác nhận OCR/HITL -> VALID
  - T10_BANG_DIEM học kỳ đang học (chưa có điểm) -> vẫn VALID (không phạt R4C)
  - Đồng bộ danh mục Anh văn 4–5 (ENGL430437, ENGL530537) -> VALID (0 cảnh báo R41)
  - Kiểm tra câu chữ HITL: trạng thái VALID không chứa cụm 'tự động tiếp nhận'

Cách chạy:
  python pipeline/evaluation/test_post_audit_rules.py
"""
import os
import sys
from datetime import date

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from pipeline.core.rule_engine import AcademicRuleEngine, STATUS_VALID, STATUS_WARNING


def _failed_ids(rep):
    return {r["rule_id"] for r in rep.get("rules", []) if not r.get("passed")}


def run_tests():
    eng = AcademicRuleEngine(reference_date=date(2026, 11, 29))
    cases = []

    # 1. R34 trên đủ 8 biểu mẫu có ô SĐT (khi thiếu phone -> phải có R34 WARNING + needs_manual_review=True)
    phone_forms = [
        ("T01_DIEM_I", {"student_name": "Nguyễn Văn An", "student_id": "23110166", "date": "15/09/2026"},
         [{"course_code": "MATH141701", "course_name": "Toán cao cấp 1", "credits": "4"}], 5, 0),
        ("T03_CHUYEN_HE", {"student_name": "Nguyễn Văn An", "student_id": "23110166", "reason": "Chuyển hệ", "date": "15/09/2026"},
         [], 1, 2),
        ("T04_CHUYEN_DIEM", {"student_name": "Nguyễn Văn An", "student_id": "23110166", "date": "15/09/2026"},
         [{"course_code": "ENGL130137", "course_name": "Anh văn 1", "credits": "3", "score": "8.0"}], 1, 1),
        ("T05_BAO_LUU", {"student_name": "Nguyễn Văn An", "student_id": "23110166", "date": "15/09/2026"},
         [{"course_code": "PRTE230385", "course_name": "Kỹ thuật lập trình", "credits": "3", "score": "8.0"}], 1, 1),
        ("T06_BAN_SAO_SO_GOC", {"student_name": "Nguyễn Văn An", "degree_info": "Đại học", "date": "15/09/2026"},
         [], 1, 1),
        ("T07_CHUYEN_DIEM_NN", {"student_name": "Nguyễn Văn An", "student_id": "23110166", "date": "15/09/2026"},
         [{"course_code": "ENGL430437", "course_name": "Anh văn 4", "credits": "3", "score": "10.0"}], 1, 1),
        ("T08_THAY_THE_MON", {"student_name": "Nguyễn Văn An", "student_id": "23110166", "date": "15/09/2026"},
         [{"course_code": "MATH141701", "course_name": "Toán cao cấp 1", "credits": "4"}], 3, 2),
        ("T09_MIEN_THI", {"student_name": "Nguyễn Văn An", "student_id": "23110166", "date": "15/09/2026"},
         [{"course_code": "MATH141701", "course_name": "Toán cao cấp 1", "credits": "4"}], 1, 1),
    ]
    for ft, ents, courses, ns, nst in phone_forms:
        rep = eng.validate({"entities": ents, "courses_table": courses, "verification": {"signature_count": ns, "stamp_count": nst}}, form_type=ft)
        ok = (rep["status"] == STATUS_WARNING and "R34" in _failed_ids(rep) and rep["needs_manual_review"])
        cases.append((f"R34_{ft}_missing_phone", ok, f"status={rep['status']} failed={sorted(_failed_ids(rep))}"))

    # 2. T02_HOC_2CTDT KHÔNG có ô SĐT trên tờ giấy -> thiếu phone vẫn VALID
    rep_t02 = eng.validate({
        "entities": {"student_name": "Võ Ngọc Thanh", "student_id": "24110399", "major": "Kỹ thuật Điện", "date": "15/09/2026"},
        "courses_table": [],
        "verification": {"signature_count": 1, "stamp_count": 1},
    }, form_type="T02_HOC_2CTDT")
    cases.append(("T02_no_phone_field_still_VALID", rep_t02["status"] == STATUS_VALID and "R34" not in _failed_ids(rep_t02),
                  f"status={rep_t02['status']} failed={sorted(_failed_ids(rep_t02))}"))

    # 3. R4C thiếu điểm trên T04 & T07 -> WARNING + R4C
    for ft in ("T04_CHUYEN_DIEM", "T07_CHUYEN_DIEM_NN"):
        rep = eng.validate({
            "entities": {"student_name": "Nguyễn Văn An", "student_id": "23110166", "phone": "0901234567", "date": "15/09/2026"},
            "courses_table": [{"course_code": "ENGL130137", "course_name": "Anh văn 1", "credits": "3", "score": ""}],
            "verification": {"signature_count": 1, "stamp_count": 1},
        }, form_type=ft)
        cases.append((f"R4C_{ft}_missing_score", rep["status"] == STATUS_WARNING and "R4C" in _failed_ids(rep),
                      f"status={rep['status']} failed={sorted(_failed_ids(rep))}"))

    # 4. T10_BANG_DIEM học kỳ đang học (chưa có điểm) -> vẫn VALID (không phạt R4C)
    rep_t10 = eng.validate({
        "entities": {"student_name": "Nguyễn Văn An", "student_id": "23110166"},
        "courses_table": [{"course_code": "PRTE230385", "course_name": "Kỹ thuật lập trình", "credits": "3", "score": ""}],
        "verification": {"signature_count": 0, "stamp_count": 0},
    }, form_type="T10_BANG_DIEM")
    cases.append(("T10_in_progress_course_no_R4C", rep_t10["status"] == STATUS_VALID and "R4C" not in _failed_ids(rep_t10),
                  f"status={rep_t10['status']} failed={sorted(_failed_ids(rep_t10))}"))

    # 5. Đồng bộ danh mục Anh văn 4 & 5 (ENGL430437, ENGL530537) trên T07 -> VALID 100% + wording không tự động tiếp nhận
    rep_t07_ok = eng.validate({
        "entities": {"student_name": "Nguyễn Văn An", "student_id": "23110166", "phone": "0901234567", "date": "15/09/2026"},
        "courses_table": [
            {"course_code": "ENGL430437", "course_name": "Anh văn 4", "credits": "3", "score": "10.0"},
            {"course_code": "ENGL530537", "course_name": "Anh văn 5", "credits": "3", "score": "8.0"},
        ],
        "verification": {"signature_count": 1, "stamp_count": 1},
    }, form_type="T07_CHUYEN_DIEM_NN")
    wording_ok = "tự động tiếp nhận" not in rep_t07_ok.get("status_text", "").lower()
    cases.append(("T07_ENGL4_5_catalog_sync_VALID", rep_t07_ok["status"] == STATUS_VALID and "R41" not in _failed_ids(rep_t07_ok),
                  f"status={rep_t07_ok['status']} failed={sorted(_failed_ids(rep_t07_ok))}"))
    cases.append(("HITL_wording_no_auto_accept", wording_ok, f"status_text={rep_t07_ok.get('status_text')!r}"))

    # 6. [R4D] Provenance Flag: mã suy luận từ Knowledge Base (KB_INFERRED) -> WARNING + HITL; OCR / HITL_VERIFIED -> VALID
    base_t01_ents = {"student_name": "Ngô Tuấn Quốc", "student_id": "25141235", "phone": "0985682300", "date": "03/06/2026"}
    rep_kb = eng.validate({
        "entities": base_t01_ents,
        "courses_table": [{"course_code": "NETW330480", "course_code_source": "KB_INFERRED", "course_name": "Mạng máy tính", "credits": "3", "score": "6.5"}],
        "verification": {"signature_count": 5, "stamp_count": 0},
    }, form_type="T01_DIEM_I")
    r4d_msgs = [r["message"] for r in rep_kb.get("rules", []) if r["rule_id"] == "R4D" and not r["passed"]]
    cases.append((
        "R4D_KB_INFERRED_triggers_WARNING",
        rep_kb["status"] == STATUS_WARNING and "R4D" in _failed_ids(rep_kb) and rep_kb["needs_manual_review"]
        and any("Suy luận từ KB — cần xác nhận mã trên giấy" in m for m in r4d_msgs),
        f"status={rep_kb['status']} failed={sorted(_failed_ids(rep_kb))}",
    ))

    rep_ocr = eng.validate({
        "entities": base_t01_ents,
        "courses_table": [{"course_code": "NETW330480", "course_code_source": "OCR", "course_name": "Mạng máy tính", "credits": "3", "score": "6.5"}],
        "verification": {"signature_count": 5, "stamp_count": 0},
    }, form_type="T01_DIEM_I")
    cases.append((
        "R4D_OCR_direct_stays_VALID",
        rep_ocr["status"] == STATUS_VALID and "R4D" not in _failed_ids(rep_ocr),
        f"status={rep_ocr['status']} failed={sorted(_failed_ids(rep_ocr))}",
    ))

    rep_hitl = eng.validate({
        "entities": base_t01_ents,
        "courses_table": [{"course_code": "NETW330480", "course_code_source": "HITL_VERIFIED", "course_name": "Mạng máy tính", "credits": "3", "score": "6.5"}],
        "verification": {"signature_count": 5, "stamp_count": 0},
    }, form_type="T01_DIEM_I")
    cases.append((
        "R4D_HITL_VERIFIED_clears_WARNING",
        rep_hitl["status"] == STATUS_VALID and "R4D" not in _failed_ids(rep_hitl),
        f"status={rep_hitl['status']} failed={sorted(_failed_ids(rep_hitl))}",
    ))

    # 7. [R10] MSSV đầu 1x (khóa 2019, vd 19110166) vẫn hợp lệ theo quy định 8 chữ số đầu 1x/2x
    rep_k19 = eng.validate({
        "entities": {"student_name": "Nguyễn Văn An", "student_id": "19110166", "phone": "0901234567", "date": "15/09/2026"},
        "courses_table": [{"course_code": "PRTE230385", "course_name": "Kỹ thuật lập trình", "credits": "3", "score": "8.0"}],
        "verification": {"signature_count": 1, "stamp_count": 1},
    }, form_type="T05_BAO_LUU")
    cases.append((
        "R10_cohort_1x_19110166_VALID",
        rep_k19["status"] == STATUS_VALID and "R10" not in _failed_ids(rep_k19),
        f"status={rep_k19['status']} failed={sorted(_failed_ids(rep_k19))}",
    ))

    passed = sum(1 for _, ok, _ in cases if ok)
    print("=" * 82)
    print(f"KIỂM THỬ BỔ SUNG LUẬT HẬU KIỂM (POST-AUDIT RULES v2.7): {passed}/{len(cases)} ĐẠT")
    print("=" * 82)
    for name, ok, detail in cases:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name:<36} | {detail}")
    if passed != len(cases):
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
