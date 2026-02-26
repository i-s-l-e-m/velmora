# 🌐 تغيير العنوان إلى اسم نطاق مخصص

## 🎯 الهدف:
```
من: http://127.0.0.1:5000
إلى: http://velmora.local  أو  https://velmora.com
```

---

## ✅ الحل 1: نطاق محلي (للتطوير)

### على Windows:

#### 1. افتح ملف hosts كمسؤول:
```
C:\Windows\System32\drivers\etc\hosts
```

#### 2. أضف هذا السطر:
```
127.0.0.1    velmora.local
127.0.0.1    www.velmora.local
```

#### 3. احفظ الملف

#### 4. شغّل التطبيق:
```bash
python app.py
```

#### 5. افتح:
```
http://velmora.local:5000
```

✅ **يعمل الآن!**

---

### على Mac/Linux:

#### 1. افتح Terminal وشغّل:
```bash
sudo nano /etc/hosts
```

#### 2. أضف:
```
127.0.0.1    velmora.local
127.0.0.1    www.velmora.local
```

#### 3. احفظ (Ctrl+X, ثم Y, ثم Enter)

#### 4. شغّل:
```bash
python app.py
```

#### 5. افتح:
```
http://velmora.local:5000
```

---

## ✅ الحل 2: نطاق حقيقي على الإنترنت

### الخيار أ: استخدام Ngrok (مجاني)

#### 1. حمّل ngrok:
```
https://ngrok.com/download
```

#### 2. شغّل التطبيق:
```bash
python app.py
```

#### 3. في terminal آخر:
```bash
ngrok http 5000
```

#### 4. ستحصل على:
```
https://velmora-abc123.ngrok-free.app
```

✅ **يعمل على الإنترنت!**

---

### الخيار ب: Localhost.run (مجاني)

#### 1. شغّل التطبيق:
```bash
python app.py
```

#### 2. في terminal آخر:
```bash
ssh -R 80:localhost:5000 nokey@localhost.run
```

#### 3. ستحصل على:
```
https://abc123.lhr.life
```

---

### الخيار ج: شراء نطاق حقيقي

#### 1. اشترِ نطاق من:
- Namecheap.com
- GoDaddy.com
- Domain.dz (للجزائر)

مثلاً: `velmora.com` أو `velmora.dz`

#### 2. استضف على:
- PythonAnywhere (مجاني)
- Heroku
- DigitalOcean
- VPS خاص

---

## ✅ الحل 3: تشغيل بدون رقم المنفذ

### حالياً:
```
http://velmora.local:5000  ❌ (يحتاج :5000)
```

### المطلوب:
```
http://velmora.local  ✅ (بدون :5000)
```

### الحل - غيّر المنفذ إلى 80:

في `app.py`، غيّر السطر الأخير:

```python
# من:
app.run(debug=True, host='0.0.0.0', port=5000)

# إلى:
app.run(debug=True, host='0.0.0.0', port=80)
```

**ملاحظة:** قد تحتاج صلاحيات مسؤول:

**Windows:**
```bash
# شغّل CMD كمسؤول
python app.py
```

**Mac/Linux:**
```bash
sudo python app.py
```

الآن افتح:
```
http://velmora.local  ✅ (بدون :5000)
```

---

## 🎯 الخلاصة - الطرق المتاحة:

| الطريقة | العنوان | التكلفة | سهولة |
|---------|---------|----------|--------|
| hosts محلي | velmora.local:5000 | مجاني | ⭐⭐⭐⭐⭐ |
| hosts + منفذ 80 | velmora.local | مجاني | ⭐⭐⭐⭐ |
| Ngrok | velmora.ngrok.io | مجاني | ⭐⭐⭐⭐⭐ |
| Localhost.run | xyz.lhr.life | مجاني | ⭐⭐⭐⭐ |
| نطاق حقيقي | velmora.com | $10/سنة | ⭐⭐⭐ |

---

## 🚀 التوصية:

### للتطوير المحلي:
```
استخدم ملف hosts + منفذ 80
→ http://velmora.local
```

### للمشاركة مع الآخرين:
```
استخدم Ngrok
→ https://velmora-abc.ngrok.io
```

### للنشر الفعلي:
```
اشترِ نطاق + استضافة
→ https://velmora.com
```

---

## 📝 تطبيق عملي - جرّب الآن:

### Windows:

```cmd
1. افتح Notepad كمسؤول
2. File → Open → C:\Windows\System32\drivers\etc\hosts
3. أضف في النهاية:
   127.0.0.1    velmora.local
4. احفظ
5. python app.py
6. افتح: http://velmora.local:5000
✅ يعمل!
```

---

هل تريد تطبيق أي من هذه الحلول؟ 🤔
