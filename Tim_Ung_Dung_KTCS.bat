@echo off
chcp 65001 >nul
title Tim Ung Dung KTCS xAI — Danh Muc 3 Cua (kc2027.life)
setlocal
:LOOP
cls
echo ============================================================================
echo   TRA CUU NHANH UNG DUNG KTCS xAI — DIAMOND xAI 2027 (KC2027.LIFE)
echo   Ho tro go tieng Viet co dau hoac khong dau (VD: bai giang, video, zalo)
echo   Nhan Ctrl + Shift + Q de dung khan cap | Bo trong va Enter de thoat
echo ============================================================================
echo.
set "Q="
set /p "Q=Nhap tu khoa ban can tim: "
if "%Q%"=="" goto END
echo.
if exist "%~dp001_LOI_CHUAN\scripts\1218_DanhMuc_3Cua_V01.py" (
  python "%~dp001_LOI_CHUAN\scripts\1218_DanhMuc_3Cua_V01.py" --search "%Q%"
) else if exist "%~dp01218_DanhMuc_3Cua_V01.py" (
  python "%~dp01218_DanhMuc_3Cua_V01.py" --search "%Q%"
) else (
  echo [LOI] Khong tim thay 1218_DanhMuc_3Cua_V01.py!
)
echo.
echo ----------------------------------------------------------------------------
echo Can ung dung moi? Mo: https://kc2027.life/yeu-cau.html
echo Hoac nhan nhanh Telegram: https://t.me/TuanTuTe_AI_bot
echo ----------------------------------------------------------------------------
pause
goto LOOP
:END
endlocal
