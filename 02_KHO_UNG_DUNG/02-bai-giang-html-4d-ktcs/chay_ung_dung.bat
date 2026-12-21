@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
title Bai Giang HTML 4D & Tuong Phan Studio — KTCS xAI
echo ============================================================================
echo   BAI GIANG HTML 4D & TUONG PHAN STUDIO — KTCS xAI (Nhan Ctrl+Shift+Q de dung)
echo ============================================================================
echo   [1] Mo KTCS Tuong Phan Studio (cong 7895)
echo   [2] Mo May Chu Bai Giang HTML 4D (cong 7892)
echo   [3] Mo nhanh file HTML mau offline (khong can Python)
set /p CHON="Chon che do (1/2/3, mac dinh 1): "
if "%CHON%"=="" set "CHON=1"
if "%CHON%"=="3" (
  if exist "KTCS_ENGINE_V10_LOCKED\template_index.html" start "" "KTCS_ENGINE_V10_LOCKED\template_index.html"
  popd & exit /b 0
)
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua tim thay Python 3. Hay cai nhanh bang: winget install Python.Python.3.12
  pause
  popd
  exit /b 1
)
python -c "import fastapi, uvicorn, edge_tts, PIL, numpy, requests" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai cac goi Python con thieu bang python -m pip...
  if exist "core\requirements.txt" (
    python -m pip install --user -r "core\requirements.txt"
  ) else (
    python -m pip install --user -r "requirements.txt"
  )
)
if "%CHON%"=="2" (
  start "" "http://127.0.0.1:7892/KTCS_ENGINE_V10_LOCKED/template_index.html"
  python "KTCS_ENGINE_V10_LOCKED\server_7892.py"
) else (
  start "" "http://127.0.0.1:7895/"
  python "KTCS_Tuong_Phan_Studio\studio_server.py"
)
popd
pause
