@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
title Xuong Reels AI V42 & Google Workspace MCP (Cong 8765) — KTCS xAI
echo ============================================================================
echo   GOOGLE WORKSPACE MCP & XUONG REELS AI V42 (Ctrl+Shift+Q de dung)
echo ============================================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [LOI] Chua tim thay Python 3. Hay cai nhanh bang: winget install Python.Python.3.12
  pause
  popd
  exit /b 1
)
python -c "import requests, PIL, numpy" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai cac goi Python con thieu bang python -m pip...
  if exist "core\requirements.txt" (
    python -m pip install --user -r "core\requirements.txt"
  ) else (
    python -m pip install --user -r "requirements.txt"
  )
)
echo   [1] Chay Google Workspace MCP Server (cong 8765 --serve)
echo   [2] Mo Xuong Reels AI Studio V42
echo   [3] Tu kiem chung he thong (--self-test)
set /p CHON="Chon (1/2/3, mac dinh 1): "
if "%CHON%"=="2" (
  call "Reels_AI_V42\1217_CHAY_STUDIO_REELS_AI_V42.bat"
) else if "%CHON%"=="3" (
  python "1129_Workspace_MCP_Ca_Nhan_V01.py" --self-test
) else (
  start "" "http://127.0.0.1:8765/"
  python "1129_Workspace_MCP_Ca_Nhan_V01.py" --serve
)
popd
pause
