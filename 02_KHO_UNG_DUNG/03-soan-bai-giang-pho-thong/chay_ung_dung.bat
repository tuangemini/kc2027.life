@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
title Soan Bai Giang Pho Thong Viet Nam — KTCS xAI
echo ============================================================================
echo   SOAN BAI GIANG PHO THONG VIET NAM (Cong 7895 — Nhan Ctrl+Shift+Q de dung)
echo ============================================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua tim thay Python 3. Hay cai nhanh bang: winget install Python.Python.3.12
  pause
  popd
  exit /b 1
)
start "" "http://127.0.0.1:7895/"
if exist "1125_Giao_An_Pho_Thong_V01.py" (
  python "1125_Giao_An_Pho_Thong_V01.py"
) else (
  python "core\1125_Giao_An_Pho_Thong_V01.py"
)
popd
pause
