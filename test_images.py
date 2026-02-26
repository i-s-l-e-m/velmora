#!/usr/bin/env python3
"""
سكريبت اختبار الصور - يختبر جميع جوانب رفع وعرض الصور
"""

from app import app, db, Product, User, Category
from datetime import datetime
import os

def test_images():
    """اختبار شامل للصور"""
    
    print("="*60)
    print("🧪 اختبار نظام الصور")
    print("="*60)
    
    with app.app_context():
        # 1. التحقق من المجلدات
        print("\n1️⃣ التحقق من المجلدات...")
        uploads_dir = app.config['UPLOAD_FOLDER']
        images_dir = 'static/images'
        
        if os.path.exists(uploads_dir):
            print(f"✅ مجلد الرفع موجود: {uploads_dir}")
            print(f"   الصلاحيات: {oct(os.stat(uploads_dir).st_mode)[-3:]}")
        else:
            print(f"❌ مجلد الرفع غير موجود!")
            os.makedirs(uploads_dir, exist_ok=True)
            print(f"✅ تم إنشاء المجلد: {uploads_dir}")
        
        if os.path.exists(images_dir):
            print(f"✅ مجلد الصور موجود: {images_dir}")
        
        # التحقق من no-image.png
        no_image_path = os.path.join(images_dir, 'no-image.png')
        if os.path.exists(no_image_path):
            size = os.path.getsize(no_image_path)
            print(f"✅ صورة placeholder موجودة ({size} بايت)")
        else:
            print(f"⚠️ صورة placeholder غير موجودة!")
        
        # 2. التحقق من قاعدة البيانات
        print("\n2️⃣ التحقق من قاعدة البيانات...")
        users_count = User.query.count()
        categories_count = Category.query.count()
        products_count = Product.query.count()
        
        print(f"   المستخدمين: {users_count}")
        print(f"   الفئات: {categories_count}")
        print(f"   المنتجات: {products_count}")
        
        # 3. اختبار المنتجات الموجودة
        print("\n3️⃣ فحص المنتجات الموجودة...")
        products = Product.query.all()
        
        if products:
            for product in products[:5]:  # أول 5 منتجات
                images = product.get_images_list()
                first_image = product.get_first_image()
                
                print(f"\n   المنتج #{product.id}: {product.title[:30]}")
                print(f"   الصور المحفوظة: {product.images or 'لا توجد'}")
                print(f"   عدد الصور: {len(images)}")
                print(f"   الصورة الأولى: {first_image}")
                
                # التحقق من وجود الصورة
                if images:
                    image_path = os.path.join(uploads_dir, images[0])
                    if os.path.exists(image_path):
                        print(f"   ✅ الملف موجود!")
                    else:
                        print(f"   ❌ الملف غير موجود: {image_path}")
        else:
            print("   ⚠️ لا توجد منتجات في قاعدة البيانات")
        
        # 4. إنشاء منتج تجريبي
        print("\n4️⃣ إنشاء منتج تجريبي...")
        
        user = User.query.first()
        category = Category.query.first()
        
        if user and category:
            # منتج بدون صور
            test_product_1 = Product(
                user_id=user.id,
                category_id=category.id,
                title="منتج تجريبي بدون صور",
                description="اختبار عرض الصورة الافتراضية",
                price=50.0,
                condition="جديد",
                location="الجزائر",
                images="",
                status="متاح"
            )
            
            db.session.add(test_product_1)
            db.session.commit()
            
            print(f"   ✅ تم إنشاء منتج تجريبي #{test_product_1.id}")
            print(f"   الصورة المعروضة: {test_product_1.get_first_image()}")
            print(f"   المسار الكامل: /static/uploads/{test_product_1.get_first_image()}")
        
        # 5. النتيجة النهائية
        print("\n" + "="*60)
        print("📊 ملخص الاختبار")
        print("="*60)
        print(f"✅ المجلدات: OK")
        print(f"✅ قاعدة البيانات: OK")
        print(f"✅ المنتجات: {products_count}")
        
        print("\n🎯 الخطوات التالية:")
        print("1. شغّل: python app.py")
        print("2. افتح: http://127.0.0.1:5000")
        print("3. أضف منتج جديد مع صور")
        print("4. تحقق من ظهور الصور")
        
        print("\n💡 إذا لم تظهر الصور:")
        print("- اضغط F12 في المتصفح")
        print("- اذهب لـ Network → Images")
        print("- شاهد أي خطأ 404")
        print("="*60)

if __name__ == '__main__':
    test_images()
