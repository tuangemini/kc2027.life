@echo off
chcp 65001 >nul
title XUONG PHIM TU DONG GOOGLE DRIVE - DEEPSEEK - REELS AI V14 (V03 SIEU CAP)
cd /d "%~dp0"
python "auto_drive_deepseek.py" %*
pause
