@echo off
chcp 65001 >nul
title Menu KTCS 1 Cham — Diamond xAI 2027
setlocal
set "BASE=%~dp0"
if exist "%BASE%kc2027.life\index.html" set "REPO=%BASE%kc2027.life\"
if not defined REPO set "REPO=%BASE%"

:MENU
cls
echo ============================================================================
echo   MENU KTCS 1 CHAM — DIAMOND xAI 2027 (TUAN TU TE TU TAM)
echo   Kho dang dung: %REPO%
echo ============================================================================
echo   [1] Mo Sieu Thi Ung Dung (https://kc2027.life)
echo   [2] Mo Cam Nang 6 Trang Loc (doc offline ngay tren may)
echo   [3] Mo Nhat Ky Chay Bo Sang Vrace & Than-Tam-Tri
echo   [5] Mo Chrome Sach Cong 9230 (dang nhap tai khoan cua rieng ban)
echo   [6] Mo Ngan 03_SANG_TAO_CUA_TOI (vung sang tao rieng khong bao gio bi mat)
echo   [7] Chay Cong Soi Den Bao Mat 3 Lop (kiem tra an toan truoc khi chia se)
echo   [8] Cap Nhat Ung Dung Moi Nhat (giu nguyen 03_SANG_TAO_CUA_TOI & bi mat)
echo   [0] Thoat
echo ============================================================================
set /p CHON="Nhap so ban muon mo (1,2,3,5,6,7,8,0): "

if "%CHON%"=="1" start "" "https://kc2027.life" & goto MENU
if "%CHON%"=="2" start "" "%REPO%cam-nang-bat-dau.html" & goto MENU
if "%CHON%"=="3" start "" "%REPO%02_KHO_UNG_DUNG\05-nhat-ky-vrace-than-tam-tri\nhat_ky_vrace.html" & goto MENU
if "%CHON%"=="5" call "%BASE%Mo_Chrome_Cong_9230.bat" & goto MENU
if "%CHON%"=="6" explorer "%REPO%03_SANG_TAO_CUA_TOI" & goto MENU
if "%CHON%"=="7" python "%REPO%01_LOI_CHUAN\scripts\1218_Soi_Den_Bao_Mat_V01.py" --target "%REPO%" & pause & goto MENU
if "%CHON%"=="8" call "%BASE%Cap_Nhat_Moi_Nhat.bat" & goto MENU
if "%CHON%"=="0" exit /b 0
goto MENU
