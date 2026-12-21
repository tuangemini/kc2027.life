@echo off
chcp 65001 >nul
setlocal
echo ============================================================
echo   NEONCLIPPING - 1 CHAM XUAT 3 CLIP DOC 9:16 (TOI UU CPU)
echo   Nhan Ctrl + Shift + Q bat ky luc nao de dung khan cap.
echo ============================================================
if "%~1"=="" (
    "%~dp0.venv\Scripts\python.exe" "%~dp01122_Neon_Clip_V01.py"
) else (
    "%~dp0.venv\Scripts\python.exe" "%~dp01122_Neon_Clip_V01.py" %*
)
pause
