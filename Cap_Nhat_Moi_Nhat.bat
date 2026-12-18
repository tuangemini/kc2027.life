@echo off
chcp 65001 >nul
title Cap Nhat Moi Nhat — Bao Toan 03_SANG_TAO_CUA_TOI & D:\Video
setlocal
set "BASE=%~dp0"
echo ============================================================================
echo   CAP NHAT KHO UNG DUNG KTCS xAI (AN TOAN TUYET DOI)
echo   - Cap nhat: 01_LOI_CHUAN, 02_KHO_UNG_DUNG, catalog.json, giao dien web
echo   - Bao toan 100%%: 03_SANG_TAO_CUA_TOI, KTCS_BI_MAT_CA_NHAN, D:\Video
echo ============================================================================

if exist "%BASE%.git" (
  echo [1/2] Dang cap nhat kho hien tai...
  git -C "%BASE%" pull --ff-only origin main
) else (
  if exist "%BASE%kc2027.life\.git" (
    echo [1/2] Dang cap nhat kho Public kc2027.life...
    git -C "%BASE%kc2027.life" pull --ff-only origin main
  )
  if exist "%BASE%diamond-xai-2027-vault\.git" (
    echo [2/2] Dang cap nhat kho Private diamond-xai-2027-vault...
    git -C "%BASE%diamond-xai-2027-vault" pull --ff-only origin main
  )
)

echo.
echo [HOAN TAT] Ngan 03_SANG_TAO_CUA_TOI, KTCS_BI_MAT_CA_NHAN va D:\Video van duoc giu nguyen ven!
pause
