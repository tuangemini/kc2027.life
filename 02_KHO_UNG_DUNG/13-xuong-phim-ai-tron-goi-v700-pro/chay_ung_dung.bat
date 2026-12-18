@echo off
chcp 65001 >nul
title Xuong Phim AI Tron Goi V700 Pro — KTCS xAI
pushd "%~dp0"
echo ============================================================================
echo   XUONG PHIM AI TRON GOI V700 PRO (KICH BAN - CANH QUAY - NHAC - THUYET MINH - PHU DE)
echo   Nhan Ctrl + Shift + Q bat ky luc nao de dung khan cap an toan.
echo ============================================================================
if exist "core\studio_app.py" (
  python "core\studio_app.py"
) else (
  python "studio_app.py"
)
popd
pause
