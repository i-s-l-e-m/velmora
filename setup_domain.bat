@echo off
chcp 65001 >nul
title VELMORA - Setup Custom Domain
color 0B

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║              VELMORA - إعداد النطاق المخصص                ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

echo هذا السكريبت سيضيف:
echo    velmora.local → 127.0.0.1
echo.
echo ⚠️  يجب تشغيل هذا الملف كمسؤول!
echo.

pause

echo.
echo [*] إضافة النطاق إلى ملف hosts...

echo 127.0.0.1    velmora.local >> C:\Windows\System32\drivers\etc\hosts
echo 127.0.0.1    www.velmora.local >> C:\Windows\System32\drivers\etc\hosts

if errorlevel 1 (
    echo.
    echo ❌ فشل! يجب تشغيل هذا الملف كمسؤول
    echo.
    echo كيفية التشغيل كمسؤول:
    echo    1. اضغط بزر الفأرة الأيمن على setup_domain.bat
    echo    2. اختر "Run as administrator"
    echo.
    pause
    exit /b 1
)

echo.
echo ✅ تم بنجاح!
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo يمكنك الآن فتح:
echo.
echo    http://velmora.local:5000
echo.
echo أو للتشغيل بدون :5000
echo    شغّل start.bat كمسؤول
echo.
echo ════════════════════════════════════════════════════════════
echo.

pause
