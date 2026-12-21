@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
title Tro Ly Zalo OA Tu Te (Cong 7893) — KTCS xAI
echo ============================================================================
echo   TRO LY ZALO OA TU TE (Cong 7893 — Nhan Ctrl+Shift+Q de dung)
echo ============================================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua tim thay Python 3. Hay cai nhanh bang: winget install Python.Python.3.12
  pause
  popd
  exit /b 1
)
python -c "import requests, websocket" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai cac goi Python con thieu bang python -m pip...
  if exist "core\requirements.txt" (
    python -m pip install --user -r "core\requirements.txt"
  ) else (
    python -m pip install --user -r "requirements.txt"
  )
)
start "" "http://127.0.0.1:7893/"
python "1125_Zalo_OA_Kich_Ban_V01.py" --serve
popd
pause
