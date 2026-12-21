@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
title Xuong Phim Tu Hoc FFmpeg CPU-Only — KTCS xAI
echo ============================================================================
echo   XUONG PHIM TU HOC FFMPEG CPU-ONLY (Nhan Ctrl+Shift+Q de dung)
echo ============================================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua tim thay Python 3. Hay cai nhanh bang: winget install Python.Python.3.12
  pause
  popd
  exit /b 1
)
python -c "import edge_tts, dotenv, requests" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai cac goi Python con thieu bang python -m pip...
  if exist "core\requirements.txt" (
    python -m pip install --user -r "core\requirements.txt"
  ) else (
    python -m pip install --user -r "requirements.txt"
  )
)
echo   [1] Quet Google Flow CDP 9230+ (--probe-cdp)
echo   [2] Dung phim mau 5 canh CPU-only (--render)
echo   [3] Xem tro giup (--help)
set /p CHON="Chon (1/2/3, mac dinh 1): "
if "%CHON%"=="2" ( python "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py" --render ) else if "%CHON%"=="3" ( python "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py" --help ) else ( python "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py" --probe-cdp )
popd
pause
