@echo off
chcp 65001 >nul
powershell -ExecutionPolicy Bypass -File "%~dp0Create-WebFromTemplate.ps1"
pause
