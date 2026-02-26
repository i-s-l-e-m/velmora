"""
سكريبت تحديث قاعدة البيانات - إضافة حقل العملة
Database Update Script - Add Currency Field

هذا السكريبت يضيف حقل currency إلى جدول products
This script adds the currency field to the products table
"""

from app import app, db
from sqlalchemy import text

def update_database():
    """تحديث قاعدة البيانات"""
    with app.app_context():
        try:
            # التحقق من وجود العمود
            result = db.session.execute(text("PRAGMA table_info(products)"))
            columns = [row[1] for row in result.fetchall()]
            
            if 'currency' not in columns:
                print("إضافة عمود currency إلى جدول products...")
                # إضافة العمود الجديد
                db.session.execute(text(
                    "ALTER TABLE products ADD COLUMN currency VARCHAR(3) DEFAULT 'DZD'"
                ))
                db.session.commit()
                print("✓ تم إضافة عمود currency بنجاح!")
            else:
                print("✓ عمود currency موجود بالفعل!")
                
            print("\n✓ تم تحديث قاعدة البيانات بنجاح!")
            return True
            
        except Exception as e:
            print(f"✗ خطأ في تحديث قاعدة البيانات: {e}")
            db.session.rollback()
            return False

if __name__ == '__main__':
    print("=" * 60)
    print("تحديث قاعدة بيانات VELMORA")
    print("VELMORA Database Update")
    print("=" * 60)
    print()
    
    success = update_database()
    
    print()
    if success:
        print("=" * 60)
        print("✓ اكتمل التحديث بنجاح!")
        print("✓ Update completed successfully!")
        print("=" * 60)
    else:
        print("=" * 60)
        print("✗ فشل التحديث!")
        print("✗ Update failed!")
        print("=" * 60)
