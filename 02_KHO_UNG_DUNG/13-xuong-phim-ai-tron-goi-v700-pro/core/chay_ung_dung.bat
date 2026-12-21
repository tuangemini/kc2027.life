@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
title Xuong Phim AI Tron Goi V700 Pro — KTCS xAI
echo ============================================================================
echo   XUONG PHIM AI TRON GOI V700 PRO (CPU-Only — Nhan Ctrl+Shift+Q de dung)
echo ============================================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua tim thay Python 3. Hay cai nhanh bang: winget install Python.Python.3.12
  pause
  popd
  exit /b 1
)
python -c "import customtkinter, dotenv, edge_tts, PIL, websocket, requests" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai cac goi Python con thieu bang python -m pip...
  if exist "core\requirements.txt" (
    python -m pip install --user -r "core\requirements.txt"
  ) else (
    python -m pip install --user -r "requirements.txt"
  )
)
if exist "core\studio_app.py" (
  python "core\studio_app.py"
) else (
  python "studio_app.py"
)
popd
pause
