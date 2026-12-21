@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title Stirling-PDF Pro V02 — 36 Công Cụ PDF Cục Bộ (Cong 8101)
set "CUDA_VISIBLE_DEVICES=-1"
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua co Python 3. Cai nhanh: winget install Python.Python.3.12
  pause & popd & exit /b 1
)
python -c "import fitz, PIL, qrcode" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai goi Python can thiet qua python -m pip...
  python -m pip install --user -r "core\requirements.txt"
)
start "" "http://127.0.0.1:8101/"
python "core\stirling_pdf_server.py"
popd
pause
