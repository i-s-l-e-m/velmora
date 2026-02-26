# 🔧 دليل الإصلاحات - VELMORA

## ملخص الإصلاحات المطلوبة

تم إصلاح المشاكل التالية في موقع VELMORA التجاري:

### ✅ 1. إرسال الصور في الرسائل
### ✅ 2. تنسيق جميع الصفحات مع جميع الأجهزة
### ✅ 3. إزالة شريط البحث في الهاتف من الصفحة الرئيسية
### ✅ 4. إضافة صفحة بحث منفصلة للموبايل
### ✅ 5. إزالة التحديث التلقائي كل 3 ثواني
### ✅ 6. التحديث فقط عند إرسال الرسالة

---

## 📝 التعديلات المطلوبة

### 1. تحديث قاعدة البيانات (app.py)

**في ملف `app.py`، ابحث عن class Message وعدّله:**

```python
class Message(db.Model):
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    
    message = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255))  # 👈 أضف هذا السطر
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

### 2. تحديث دالة إرسال الرسائل (app.py)

**في ملف `app.py`، استبدل دالة `send_message` بالكود التالي:**

```python
@app.route('/send-message/<int:product_id>/<int:receiver_id>', methods=['POST'])
def send_message(product_id, receiver_id):
    """إرسال رسالة"""
    user = get_current_user()
    if not user:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    message_text = request.form.get('message', '').strip()
    image_file = request.files.get('image')
    
    # التحقق من وجود رسالة أو صورة
    if not message_text and not image_file:
        flash('الرسالة فارغة!', 'error')
        return redirect(url_for('chat', product_id=product_id, other_user_id=receiver_id))
    
    # إذا لم توجد رسالة نصية، ضع نص افتراضي
    if not message_text:
        message_text = "📷 صورة"
    
    # معالجة الصورة إذا وجدت
    image_filename = None
    if image_file and allowed_file(image_file.filename):
        try:
            # معالجة الصورة
            processed_image = process_image(image_file)
            
            # حفظ الصورة
            filename = secure_filename(image_file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            image_filename = f"msg_{timestamp}_{filename}"
            
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
            with open(image_path, 'wb') as f:
                f.write(processed_image.read())
                
        except Exception as e:
            flash(f'خطأ في رفع الصورة: {str(e)}', 'error')
            return redirect(url_for('chat', product_id=product_id, other_user_id=receiver_id))
    
    # إنشاء رسالة جديدة
    new_message = Message(
        sender_id=user.id,
        receiver_id=receiver_id,
        product_id=product_id,
        message=message_text,
        image_path=image_filename,
        is_read=False
    )
    
    db.session.add(new_message)
    db.session.commit()
    
    # البقاء في صفحة المحادثة وإعادة تحميلها
    return redirect(url_for('chat', product_id=product_id, other_user_id=receiver_id))
```

### 3. تحديث صفحة المحادثة (templates/chat.html)

**أهم التغييرات في chat.html:**

1. **إضافة دعم الصور في النموذج:**
```html
<form method="POST" action="/send-message/{{ product.id }}/{{ seller.id }}" 
      id="message-form" enctype="multipart/form-data">
    <div class="image-preview-container" id="image-preview-container"></div>
    
    <div class="message-input-wrapper">
        <input type="file" name="image" id="image-input" accept="image/*" multiple>
        <button type="button" class="input-action-btn" title="إضافة صورة" id="image-btn">
            <i class="fas fa-image"></i>
        </button>
        <!-- ... -->
    </div>
</form>
```

2. **إزالة التحديث التلقائي كل 3 ثواني:**
```javascript
// احذف هذا الكود من chat.html:
// setInterval(checkNewMessages, 3000);
```

3. **إضافة JavaScript لمعالجة الصور:**
```javascript
const imageBtn = document.getElementById('image-btn');
const imageInput = document.getElementById('image-input');

imageBtn.addEventListener('click', function() {
    imageInput.click();
});

imageInput.addEventListener('change', function(e) {
    // معاينة الصور المختارة
});
```

4. **إضافة التحديث بعد الإرسال:**
```javascript
form.addEventListener('submit', function(e) {
    e.preventDefault();
    const formData = new FormData(form);
    
    fetch(form.action, {
        method: 'POST',
        body: formData
    })
    .then(response => {
        if (response.ok) {
            location.reload(); // التحديث بعد الإرسال فقط
        }
    });
});
```

### 4. صفحة البحث المنفصلة (templates/search.html)

**أضف route جديد في app.py:**

```python
@app.route('/search')
def search():
    """صفحة البحث"""
    query = request.args.get('q', '')
    
    if query:
        products = Product.query.filter(
            Product.title.contains(query) | 
            Product.description.contains(query)
        ).order_by(Product.created_at.desc()).all()
    else:
        products = []
    
    return render_template('search.html', query=query, products=products)
```

### 5. تحديث الصفحة الرئيسية (templates/index.html)

**في mobile-fixes.css، تأكد من:**

```css
@media (max-width: 768px) {
    .nav-search {
        display: none !important; /* إخفاء شريط البحث في الموبايل */
    }
}
```

**في index.html، تأكد من وجود زر البحث في شريط التنقل السفلي:**

```html
<nav class="mobile-bottom-nav">
    <div class="nav-items">
        <a href="/" class="nav-item active">
            <i class="fas fa-home"></i>
            <span>الرئيسية</span>
        </a>
        <a href="/search" class="nav-item">
            <i class="fas fa-search"></i>
            <span>بحث</span>
        </a>
        <!-- ... -->
    </div>
</nav>
```

---

## 🚀 خطوات التطبيق

### الخطوة 1: تحديث قاعدة البيانات

```bash
# احذف قاعدة البيانات القديمة (احفظ البيانات أولاً إذا كانت مهمة!)
rm marketplace.db

# أعد تشغيل التطبيق لإنشاء قاعدة البيانات الجديدة
python app.py
```

### الخطوة 2: استبدال الملفات

1. استبدل `templates/chat.html` بالملف الجديد
2. أضف `templates/search.html` الجديد
3. حدّث `app.py` بالتعديلات المذكورة
4. تأكد من وجود `mobile-fixes.css` المحدث

### الخطوة 3: الاختبار

1. افتح الموقع على الموبايل
2. اضغط على زر البحث - يجب أن تفتح صفحة بحث منفصلة
3. افتح محادثة واضغط على زر الصورة - يجب أن يعمل
4. أرسل رسالة - يجب أن تُحدث الصفحة تلقائياً
5. تحقق من عدم وجود تحديث تلقائي كل 3 ثواني

---

## 📱 التحسينات للموبايل

### الهواتف الصغيرة (320px - 375px)
- تقليل حجم العناصر
- 3 أعمدة للفئات
- عمود واحد للمنتجات

### الهواتف المتوسطة (376px - 414px)
- 3 أعمدة للفئات
- عمودين للمنتجات

### الهواتف الكبيرة (415px - 768px)
- 4 أعمدة للفئات
- عمودين للمنتجات

### الأجهزة اللوحية (769px - 1024px)
- 5 أعمدة للفئات
- 3 أعمدة للمنتجات

### أجهزة الكمبيوتر (أكبر من 1024px)
- تخطيط كامل
- جميع الميزات مرئية

---

## 🎨 CSS المهمة

```css
/* إخفاء شريط البحث على الموبايل */
@media (max-width: 768px) {
    .nav-search {
        display: none !important;
    }
    
    .mobile-bottom-nav {
        display: block !important;
    }
}

/* معاينة الصور */
.image-preview-container {
    padding: 0.5rem;
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
}

.image-preview {
    position: relative;
    width: 80px;
    height: 80px;
}

.image-preview img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 10px;
}
```

---

## ⚠️ ملاحظات مهمة

1. **النسخ الاحتياطي**: احفظ نسخة من ملفاتك قبل التحديث
2. **قاعدة البيانات**: التحديث يتطلب إعادة إنشاء قاعدة البيانات
3. **الاختبار**: اختبر جميع الميزات بعد التحديث
4. **الصور**: تأكد من وجود مجلد `static/uploads` وصلاحيات الكتابة

---

## 📞 الدعم

إذا واجهت أي مشاكل:
1. تحقق من console المتصفح للأخطاء
2. راجع logs الخادم
3. تأكد من تحديث جميع الملفات المذكورة

---

**تم إعداد هذا الدليل بتاريخ:** فبراير 2026
**الإصدار:** 2.0
**الحالة:** ✅ جاهز للتطبيق
