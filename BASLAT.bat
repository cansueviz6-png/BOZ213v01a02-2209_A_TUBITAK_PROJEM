@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
if errorlevel 1 (echo Python veya pip kurulumunu kontrol et. & pause & exit /b 1)
py main.py
pause
