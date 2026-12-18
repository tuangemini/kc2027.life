@echo off
chcp 65001 >nul
title Cap Nhat Loi Khong Xung Dot - Bao Toan 100%% custom/ va 03_SANG_TAO_CUA_TOI
setlocal
pushd "%~dp0"
set "NOPAUSE=%~1"
echo ============================================================================
echo   CAP NHAT LOI KHONG XUNG DOT — DIAMOND xAI 2027 (TUAN TU TE TU TAM)
echo   - Chi cap nhat: 01_LOI_CHUAN/, core/, catalog.json, MANIFEST_TONG.json, skill-hoc-vien/
echo   - Bao toan 100%%: custom/, 03_SANG_TAO_CUA_TOI/, KTCS_BI_MAT_CA_NHAN/, D:\Video
echo ============================================================================

if exist ".git" (
  git fetch origin main
  if errorlevel 1 (
    echo [LOI] Khong ket noi duoc GitHub. Kiem tra mang va thu lai.
    popd
    if /i not "%NOPAUSE%"=="--no-pause" pause
    exit /b 1
  )
  git checkout origin/main -- 01_LOI_CHUAN catalog.json MANIFEST_TONG.json skill-hoc-vien downloads index.html cam-nang-bat-dau.html 2>nul
  for /d %%D in ("02_KHO_UNG_DUNG\*") do (
    if exist "%%~fD\core" (
      git checkout origin/main -- "02_KHO_UNG_DUNG/%%~nxD/core" "02_KHO_UNG_DUNG/%%~nxD/MANIFEST.json" "02_KHO_UNG_DUNG/%%~nxD/app.json" "02_KHO_UNG_DUNG/%%~nxD/SETUP_1_CHAM.md" 2>nul
    )
  )
  echo [THANH CONG] Da cap nhat sach se lop core/ va 01_LOI_CHUAN/.
) else (
  echo [CANH BAO] Thu muc hien tai chua phai kho Git. Hay chay tu thu muc da git clone.
)

echo [BAO TOAN 100%%] Tat ca tep trong custom/, 03_SANG_TAO_CUA_TOI/, KTCS_BI_MAT_CA_NHAN/ va D:\Video duoc giu nguyen!
popd
if /i not "%NOPAUSE%"=="--no-pause" pause
