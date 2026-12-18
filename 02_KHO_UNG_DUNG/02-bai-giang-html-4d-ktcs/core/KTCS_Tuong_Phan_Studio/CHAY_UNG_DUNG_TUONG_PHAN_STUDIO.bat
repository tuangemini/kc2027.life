@echo off
chcp 65001 >nul
cd /d "%~dp0"
title KTCS Contrast Studio - Port 7895

echo ===============================================================================
echo   KTCS CONTRAST STUDIO - XUONG KIEN TAO BAI GIANG TUONG PHAN THI GIAC xAI
echo   Phong cach VnExpress 17 Khac Biet + Google Flow Da Tai Khoan + HTML 4D
echo ===============================================================================

netstat -ano | findstr :7895 >nul
if %errorlevel% neq 0 (
    echo [1/2] Dang khoi dong may chu Studio Port 7895...
    start "" /min python "%~dp0studio_server.py"
    timeout /t 2 /nobreak >nul
) else (
    echo [1/2] May chu Studio Port 7895 da san sang!
)

netstat -ano | findstr :7892 >nul
if %errorlevel% neq 0 (
    echo [1b] Dang khoi dong may chu Hub Port 7892...
    start "" /min python "%USERPROFILE%\Downloads\00_ANTIGRAVITY\TRAIN THE TRAINERS\server_hub_7892.py"
    timeout /t 2 /nobreak >nul
)

echo [2/2] Dang mo Studio tren trinh duyet...
start "" "http://127.0.0.1:7895/"
