@echo off
chcp 65001 >nul
title HCMUTE DocAI - Công cụ Bấm giờ & Ghi Log HITL Công bằng
echo ===============================================================================
echo        TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP. HỒ CHÍ MINH (HCMUTE)
echo           CÔNG CỤ BẤM GIỜ & GHI LOG THÔ THỰC NGHIỆM HITL CÔNG BẰNG
echo ===============================================================================
echo.

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

echo Đang khởi động Công cụ Bấm giờ HITL trên http://localhost:8502 ...
echo (Không trùng cổng 8501 với app.py chính)
echo.
streamlit run hitl_timer_app.py --server.port=8502 --server.address=localhost
pause
