@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title KTCS Hub 6 Tinh Hoa Toan Cau V02 (8100-8106)
set "CUDA_VISIBLE_DEVICES=-1"
where python >nul 2>nul
if errorlevel 1 ( echo [LOI] Chua co Python 3. Cai: winget install Python.Python.3.12 & pause & popd & exit /b 1 )
python -c "import fitz, PIL, qrcode, yaml" >nul 2>nul
if errorlevel 1 ( python -m pip install --user -r "core\requirements.txt" )
start "" "http://127.0.0.1:8100/KTCS_Hub_6_Ung_Dung.html"
python "core\run_all_daemons.py"
popd
pause
