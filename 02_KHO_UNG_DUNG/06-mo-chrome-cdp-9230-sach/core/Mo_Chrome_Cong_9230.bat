@echo off
chcp 65001 >nul
setlocal
set "PROFILE_DIR=%USERPROFILE%\KTCS_Chrome_Sach_9230"
if not exist "%PROFILE_DIR%" mkdir "%PROFILE_DIR%"
set "CHROME_EXE="
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=C:\Program Files\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE (
  echo [LOI] Khong tim thay Google Chrome tren may tinh nay.
  pause
  exit /b 1
)
echo Dang mo Chrome sach cong 9230 (ho so rieng cua ban tai %PROFILE_DIR%)...
start "" "%CHROME_EXE%" --remote-debugging-port=9230 --user-data-dir="%PROFILE_DIR%" --no-first-run
