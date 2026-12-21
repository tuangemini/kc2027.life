@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title NeonClipping Cat Clip & Phu De AI (Cong 8770 — CPU-Only)
set "OLLAMA_LLM_LIBRARY=cpu"
set "OLLAMA_VULKAN=false"
set "CUDA_VISIBLE_DEVICES=-1"
echo ============================================================================
echo   NEONCLIPPING CAT CLIP AI — KTCS xAI (Cong 8770, CPU-only, Ctrl+Shift+Q)
echo ============================================================================
set "PY_CMD="
for %%V in (3.12 3.13 3.11 3.10) do (
  if not defined PY_CMD (
    py -%%V -c "import sys; exit(0)" >nul 2>nul && set "PY_CMD=py -%%V"
  )
)
if not defined PY_CMD if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
if not defined PY_CMD if exist "C:\Program Files\Python312\python.exe" set "PY_CMD="C:\Program Files\Python312\python.exe""
if not defined PY_CMD (
  python -c "import sys; exit(0 if (3,10)<=sys.version_info[:2]<=(3,13) else 1)" >nul 2>nul && set "PY_CMD=python"
)
if not defined PY_CMD (
  echo [LUU Y] May dang dung Python 3.14+ (hoac chua co Python 3.10-3.13).
  echo Mot so thu vien video/phu de (av, faster-whisper) can Python 3.12 de khong loi bien dich.
  echo Dang thu cai song song Python 3.12 (khong anh huong Python 3.14 cua ban)...
  winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
  if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
  if not defined PY_CMD set "PY_CMD=py -3.12"
)
if not exist ".venv\Scripts\python.exe" (
  echo [MOI TRUONG] Dang tao .venv rieng bang %PY_CMD%...
  %PY_CMD% -m venv ".venv"
)
set "VPY=.venv\Scripts\python.exe"
if not exist "%VPY%" set "VPY=python"
"%VPY%" -c "import fastapi, uvicorn, yt_dlp, PIL, numpy" >nul 2>nul
if errorlevel 1 (
  echo [CAI DAT] Dang cai cac goi Python can thiet qua python -m pip...
  if exist "core\requirements.txt" (
    "%VPY%" -m pip install -r "core\requirements.txt"
  ) else (
    "%VPY%" -m pip install -r "requirements.txt"
  )
)
start "" "http://127.0.0.1:8770/"
if exist "app.py" (
  "%VPY%" "app.py"
) else (
  "%VPY%" "core\app.py"
)
popd
pause
