@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
title Kho Tri Thuc SQLite & Trung Tam Dieu Phoi 7897 — KTCS xAI
echo ============================================================================
echo   TRUNG TAM DIEU PHOI & KHO TRI THUC (Cong 7897 — Ctrl+Shift+Q de dung)
echo ============================================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua tim thay Python 3. Hay cai nhanh bang: winget install Python.Python.3.12
  pause
  popd
  exit /b 1
)
start "" "http://127.0.0.1:7897/"
python "1130_Trung_Tam_Dieu_Phoi_Web_V01.py"
popd
pause
