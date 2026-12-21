@echo off
chcp 65001 >nul
echo Dang dung an toan cac cong 8100-8106...
for %%P in (8100 8101 8102 8103 8104 8105 8106) do (
  for /f "tokens=5" %%I in ('netstat -aon ^| findstr ":%%P " ^| findstr LISTENING') do taskkill /F /PID %%I >nul 2>nul
)
echo [XONG] Da dung sach se 7 cong KTCS V02.
pause
