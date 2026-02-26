#!/usr/bin/env python3
"""
VELMORA - سكريبت التشغيل المحسّن
يتحقق من المكتبات ويثبتها تلقائياً
"""

import sys
import subprocess
import os

def print_header():
    """طباعة رأس البرنامج"""
    print("\n" + "="*60)
    print("          🛍️  VELMORA - منصة البيع والشراء")
    print("="*60)

def check_python_version():
    """التحقق من إصدار Python"""
    print("\n[1/4] التحقق من Python...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ يتطلب Python 3.7 أو أحدث")
        print(f"   الإصدار الحالي: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def install_packages():
    """تثبيت المكتبات المطلوبة"""
    print("\n[2/4] تثبيت المكتبات...")
    packages = [
        'flask',
        'flask-sqlalchemy',
        'pillow',
        'werkzeug'
    ]
    
    try:
        for package in packages:
            print(f"   تثبيت {package}...")
            subprocess.check_call(
                [sys.executable, '-m', 'pip', 'install', package, '--quiet'],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        print("✅ تم تثبيت جميع المكتبات")
        return True
    except Exception as e:
        print(f"❌ فشل تثبيت المكتبات: {e}")
        print("\n💡 حاول يدوياً:")
        print("   pip install flask flask-sqlalchemy pillow werkzeug")
        return False

def check_files():
    """التحقق من وجود الملفات المطلوبة"""
    print("\n[3/4] التحقق من الملفات...")
    required_files = [
        'app.py',
        'templates/index.html',
        'static/css/style.css'
    ]
    
    missing = []
    for file in required_files:
        if not os.path.exists(file):
            missing.append(file)
    
    if missing:
        print(f"❌ ملفات مفقودة: {', '.join(missing)}")
        return False
    
    print("✅ جميع الملفات موجودة")
    return True

def start_app():
    """تشغيل التطبيق"""
    print("\n[4/4] تشغيل VELMORA...")
    print("="*60)
    
    try:
        # استيراد وتشغيل التطبيق
        import app
        # التطبيق سيبدأ من داخل if __name__ == '__main__'
    except Exception as e:
        print(f"\n❌ خطأ في التشغيل: {e}")
        print("\n💡 تفاصيل الخطأ:")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def main():
    """الوظيفة الرئيسية"""
    print_header()
    
    # التحقق من Python
    if not check_python_version():
        input("\nاضغط Enter للخروج...")
        sys.exit(1)
    
    # تثبيت المكتبات
    if not install_packages():
        input("\nاضغط Enter للخروج...")
        sys.exit(1)
    
    # التحقق من الملفات
    if not check_files():
        input("\nاضغط Enter للخروج...")
        sys.exit(1)
    
    # تشغيل التطبيق
    start_app()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  تم إيقاف التطبيق")
    except Exception as e:
        print(f"\n❌ خطأ: {e}")
        input("\nاضغط Enter للخروج...")
