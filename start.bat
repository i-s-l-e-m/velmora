@echo off
chcp 65001 >nul
title VELMORA - Starting...
color 0A

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                        VELMORA                             ║
echo ║              منصة البيع والشراء                           ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

python run.py

if errorlevel 1 (
    echo.
    echo ❌ حدث خطأ في التشغيل
    echo.
    echo 💡 حاول يدوياً:
    echo    1. pip install flask flask-sqlalchemy pillow werkzeug
    echo    2. python app.py
    echo.
)

pause
