@echo off
chcp 65001 >nul
title REELS AI STUDIO PRO V14 - XUONG PHIM V03
cd /d "%~dp0"
start "" pythonw "01_Reels_AI_Studio_Pro.py" || python "01_Reels_AI_Studio_Pro.py"

