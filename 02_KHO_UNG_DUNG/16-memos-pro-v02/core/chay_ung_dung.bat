@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title Memos Pro V02 — Sổ Tay Nhật Ký Biết Ơn & Ô 2 (Cong 8103)
set "CUDA_VISIBLE_DEVICES=-1"
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua co Python 3. Cai nhanh: winget install Python.Python.3.12
  pause & popd & exit /b 1
)
python -c "import sqlite3" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai goi Python can thiet qua python -m pip...
  python -m pip install --user -r "core\requirements.txt"
)
start "" "http://127.0.0.1:8103/"
python "core\memos_local_server.py"
popd
pause
