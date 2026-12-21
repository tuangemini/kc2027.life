@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"
title Website Ca Nhan Di San — KTCS xAI
echo ============================================================================
echo   WEBSITE CA NHAN DI SAN — KHOI TAO NHANH KHONG CAN GIT/GH
echo ============================================================================
echo   [1] Mo ngay giao dien thiet ke & xuat index.html tren trinh duyet
echo   [2] Tao thu muc du an Website rieng tren may bang PowerShell
set /p CHON="Chon (1/2, mac dinh 1): "
if "%CHON%"=="2" (
  powershell -ExecutionPolicy Bypass -File "Create-WebFromTemplate.ps1"
) else (
  if exist "website_di_san_mau.html" (
    start "" "website_di_san_mau.html"
  ) else (
    start "" "core\website_di_san_mau.html"
  )
)
popd
pause
