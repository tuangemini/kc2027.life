@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title OpenHabitTracker Pro V02 — Kỷ Luật Thân – Tâm – Trí (Cong 8106)
set "CUDA_VISIBLE_DEVICES=-1"
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua co Python 3. Cai nhanh: winget install Python.Python.3.12
  pause & popd & exit /b 1
)
python -c "import yaml" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai goi Python can thiet qua python -m pip...
  python -m pip install --user -r "core\requirements.txt"
)
start "" "http://127.0.0.1:8106/"
python "core\open_habit_tracker_server.py"
popd
pause
