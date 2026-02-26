from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os

# إنشاء التطبيق
app = Flask(__name__)

# إعدادات التطبيق
import secrets as _secrets
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', '68e439c6105bf58a4e2989522b1c361670f68a27efefa2dae0077f7133780805')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///marketplace.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# مجلد الرفع — على Railway يستخدم /tmp لأن الـ filesystem مؤقت
_upload_folder = os.environ.get('UPLOAD_FOLDER', 'static/uploads')
app.config['UPLOAD_FOLDER'] = _upload_folder
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# إنشاء مجلد uploads إذا لم يكن موجوداً
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# إنشاء قاعدة البيانات
db = SQLAlchemy(app)

# ==================== النماذج (Models) ====================

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    location = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    products = db.relationship('Product', backref='owner', lazy=True, cascade='all, delete-orphan')
    messages_sent = db.relationship('Message', foreign_keys='Message.sender_id', backref='sender', lazy=True)
    messages_received = db.relationship('Message', foreign_keys='Message.receiver_id', backref='receiver', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    name_ar = db.Column(db.String(50), nullable=False)
    icon = db.Column(db.String(50))
    
    products = db.relationship('Product', backref='category', lazy=True)

class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default='DZD')  # حقل العملة الجديد
    condition = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    images = db.Column(db.Text)
    status = db.Column(db.String(20), default='متاح')
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    messages = db.relationship('Message', backref='product', lazy=True, cascade='all, delete-orphan')
    
    def get_images_list(self):
        if self.images:
            return self.images.split(',')
        return []
    
    def get_first_image(self):
        images = self.get_images_list()
        if images and images[0]:
            return images[0]
        return '../images/no-image.png'
    
    def get_currency_symbol(self):
        """الحصول على رمز العملة"""
        currency_symbols = {
            'DZD': 'دج',
            'USD': '$',
            'EUR': '€',
            'GBP': '£',
            'SAR': 'ر.س',
            'AED': 'د.إ',
            'EGP': 'ج.م',
            'TND': 'د.ت',
            'MAD': 'د.م'
        }
        return currency_symbols.get(self.currency, 'دج')

class Message(db.Model):
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    
    message = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255))  # مسار الصورة المرفقة
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ==================== وظائف مساعدة ====================

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_image(file):
    """معالجة وتحسين الصور قبل الحفظ"""
    from PIL import Image
    import io
    
    # فتح الصورة
    img = Image.open(file)
    
    # تحويل RGBA إلى RGB إذا لزم الأمر
    if img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = background
    
    # الحجم المطلوب
    max_width = 800
    max_height = 600
    
    # حساب النسبة
    img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
    
    # قص الصورة لتكون بنسبة 4:3
    width, height = img.size
    target_ratio = 4 / 3
    current_ratio = width / height
    
    if current_ratio > target_ratio:
        # الصورة عريضة جداً، قص من الجوانب
        new_width = int(height * target_ratio)
        left = (width - new_width) // 2
        img = img.crop((left, 0, left + new_width, height))
    elif current_ratio < target_ratio:
        # الصورة طويلة جداً، قص من الأعلى والأسفل
        new_height = int(width / target_ratio)
        top = (height - new_height) // 2
        img = img.crop((0, top, width, top + new_height))
    
    # حفظ الصورة المحسّنة
    output = io.BytesIO()
    img.save(output, format='JPEG', quality=85, optimize=True)
    output.seek(0)
    
    return output

def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

def get_unread_messages_count(user_id):
    """حساب عدد الرسائل غير المقروءة"""
    if not user_id:
        return 0
    return Message.query.filter_by(receiver_id=user_id, is_read=False).count()

# ==================== المسارات (Routes) ====================

@app.route('/')
def index():
    """الصفحة الرئيسية - عرض أحدث المنتجات"""
    categories = Category.query.all()
    products = Product.query.order_by(Product.created_at.desc()).limit(12).all()
    
    # حساب الرسائل غير المقروءة
    unread_count = 0
    user = get_current_user()
    if user:
        unread_count = Message.query.filter_by(receiver_id=user.id, is_read=False).count()
    
    return render_template('index.html', categories=categories, products=products, unread_count=unread_count)

@app.route('/category/<int:category_id>')
def category(category_id):
    """عرض المنتجات حسب الفئة"""
    category = Category.query.get_or_404(category_id)
    products = Product.query.filter_by(category_id=category_id).order_by(Product.created_at.desc()).all()
    return render_template('category.html', category=category, products=products)

@app.route('/search')
def search():
    """البحث عن المنتجات"""
    query = request.args.get('q', '')
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    radius = request.args.get('radius', 50, type=float)  # km
    
    if query:
        products = Product.query.filter(
            (Product.title.contains(query)) | 
            (Product.description.contains(query))
        ).all()
    else:
        products = Product.query.all()
    
    # ترتيب حسب المسافة إذا تم تحديد الموقع
    user_lat = lat
    user_lng = lng
    if user_lat and user_lng:
        import math
        def haversine(lat1, lon1, lat2, lon2):
            R = 6371
            dlat = math.radians(lat2 - lat1)
            dlon = math.radians(lon2 - lon1)
            a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
            return R * 2 * math.asin(math.sqrt(a))
        
        products_with_dist = []
        for p in products:
            if p.latitude and p.longitude:
                dist = haversine(user_lat, user_lng, p.latitude, p.longitude)
                if dist <= radius:
                    products_with_dist.append((dist, p))
            else:
                products_with_dist.append((9999, p))
        
        products_with_dist.sort(key=lambda x: x[0])
        products = [p for _, p in products_with_dist]
    
    return render_template('search.html', query=query, products=products, user_lat=user_lat, user_lng=user_lng, radius=radius)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """عرض تفاصيل المنتج"""
    product = Product.query.get_or_404(product_id)
    
    similar_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id
    ).limit(4).all()
    
    return render_template('product.html', product=product, similar_products=similar_products)

@app.route('/add-product', methods=['GET', 'POST'])
def add_product():
    """إضافة منتج جديد"""
    # التحقق من تسجيل الدخول
    user = get_current_user()
    if not user:
        flash('يجب تسجيل الدخول أولاً لإضافة إعلان', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        price = request.form.get('price')
        currency = request.form.get('currency', 'DZD')  # الحصول على العملة المختارة
        category_id = request.form.get('category_id')
        condition = request.form.get('condition')
        location = request.form.get('location')
        
        # معالجة الصور
        uploaded_images = []
        if 'images' in request.files:
            files = request.files.getlist('images')
            for file in files:
                if file and allowed_file(file.filename):
                    # معالجة الصورة
                    try:
                        processed_image = process_image(file)
                        
                        # إنشاء اسم فريد
                        filename = secure_filename(file.filename)
                        name_without_ext = filename.rsplit('.', 1)[0]
                        unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{name_without_ext}.jpg"
                        
                        # حفظ الصورة المعالجة
                        image_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                        with open(image_path, 'wb') as f:
                            f.write(processed_image.read())
                        
                        uploaded_images.append(unique_filename)
                    except Exception as e:
                        print(f"خطأ في معالجة الصورة: {e}")
                        continue
        
        # إنشاء منتج جديد
        new_product = Product(
            user_id=user.id,
            category_id=category_id,
            title=title,
            description=description,
            price=float(price),
            currency=currency,  # إضافة العملة
            condition=condition,
            location=location,
            latitude=float(request.form.get('latitude')) if request.form.get('latitude') else None,
            longitude=float(request.form.get('longitude')) if request.form.get('longitude') else None,
            images=','.join(uploaded_images) if uploaded_images else '',
            status='متاح'
        )
        
        db.session.add(new_product)
        db.session.commit()
        
        flash('تم إضافة الإعلان بنجاح! 🎉', 'success')
        return redirect(url_for('product_detail', product_id=new_product.id))
    
    categories = Category.query.all()
    return render_template('add_product.html', categories=categories)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """صفحة تسجيل الدخول"""
    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email')
        password = request.form.get('password')
        
        # البحث بالبريد الإلكتروني أو اسم المستخدم
        user = User.query.filter(
            (User.email == username_or_email) | (User.username == username_or_email)
        ).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'مرحباً بك {user.username}! 👋', 'success')
            return redirect(url_for('index'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    """تسجيل مستخدم جديد"""
    username = request.form.get('username')
    email = request.form.get('email')
    phone = request.form.get('phone')
    location = request.form.get('location')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')
    
    # التحقق من تطابق كلمات المرور
    if password != confirm_password:
        flash('كلمات المرور غير متطابقة', 'error')
        return redirect(url_for('login'))
    
    # التحقق من صحة البريد الإلكتروني
    import re
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        flash('البريد الإلكتروني غير صحيح', 'error')
        return redirect(url_for('login'))
    
    # التحقق من رقم الهاتف (يجب أن يكون أرقام فقط)
    phone_clean = phone.replace(' ', '').replace('-', '').replace('+', '')
    if not phone_clean.isdigit() or len(phone_clean) < 8:
        flash('رقم الهاتف غير صحيح (يجب أن يكون 8 أرقام على الأقل)', 'error')
        return redirect(url_for('login'))
    
    # التحقق من عدم وجود المستخدم
    if User.query.filter_by(email=email).first():
        flash('البريد الإلكتروني مستخدم بالفعل', 'error')
        return redirect(url_for('login'))
    
    if User.query.filter_by(username=username).first():
        flash('اسم المستخدم مستخدم بالفعل', 'error')
        return redirect(url_for('login'))
    
    if User.query.filter_by(phone=phone_clean).first():
        flash('رقم الهاتف مستخدم بالفعل', 'error')
        return redirect(url_for('login'))
    
    # إنشاء مستخدم جديد
    new_user = User(
        username=username,
        email=email,
        phone=phone_clean,
        location=location
    )
    new_user.set_password(password)
    
    db.session.add(new_user)
    db.session.commit()
    
    # تسجيل الدخول تلقائياً
    session['user_id'] = new_user.id
    session['username'] = new_user.username
    
    flash(f'تم إنشاء حسابك بنجاح! مرحباً بك {username} 🎉', 'success')
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    """تسجيل الخروج"""
    session.clear()
    flash('تم تسجيل الخروج بنجاح', 'success')
    return redirect(url_for('index'))

@app.route('/profile')
def profile():
    """صفحة الملف الشخصي"""
    user = get_current_user()
    if not user:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    user_products = Product.query.filter_by(user_id=user.id).order_by(Product.created_at.desc()).all()
    return render_template('profile.html', user=user, products=user_products)

@app.route('/messages')
def messages():
    """صفحة الرسائل - عرض جميع المحادثات"""
    user = get_current_user()
    if not user:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    # الحصول على جميع المحادثات
    sent_messages = Message.query.filter_by(sender_id=user.id).all()
    received_messages = Message.query.filter_by(receiver_id=user.id).all()
    
    # تجميع المحادثات حسب المنتج والمستخدم الآخر
    conversations_dict = {}
    
    for msg in sent_messages + received_messages:
        other_user_id = msg.receiver_id if msg.sender_id == user.id else msg.sender_id
        key = (msg.product_id, other_user_id)
        
        if key not in conversations_dict:
            other_user = User.query.get(other_user_id)
            product = Product.query.get(msg.product_id)
            conversations_dict[key] = {
                'product_id': msg.product_id,
                'product': product,
                'other_user': other_user,
                'last_message': msg.message,
                'last_message_time': msg.created_at.strftime('%H:%M'),
                'last_message_date': msg.created_at,
                'unread_count': 0
            }
        else:
            # تحديث آخر رسالة إذا كانت أحدث
            if msg.created_at > conversations_dict[key]['last_message_date']:
                conversations_dict[key]['last_message'] = msg.message
                conversations_dict[key]['last_message_time'] = msg.created_at.strftime('%H:%M')
                conversations_dict[key]['last_message_date'] = msg.created_at
        
        # عد الرسائل غير المقروءة
        if msg.receiver_id == user.id and not msg.is_read:
            conversations_dict[key]['unread_count'] += 1
    
    conversations = list(conversations_dict.values())
    conversations.sort(key=lambda x: x['last_message_date'], reverse=True)
    
    return render_template('messages.html', conversations=conversations)

@app.route('/chat/<int:product_id>')
@app.route('/chat/<int:product_id>/<int:other_user_id>')
def chat(product_id, other_user_id=None):
    """صفحة المحادثة - تعمل للمشتري والبائع"""
    user = get_current_user()
    if not user:
        flash('يجب تسجيل الدخول أولاً للمراسلة', 'error')
        return redirect(url_for('login'))
    
    product = Product.query.get_or_404(product_id)
    
    # تحديد الطرف الآخر في المحادثة
    if other_user_id:
        # تم تحديد المستخدم الآخر (من صفحة الرسائل)
        other_user = User.query.get_or_404(other_user_id)
    else:
        # لم يتم تحديد (من صفحة المنتج)
        # إذا كان المستخدم هو البائع، لا يمكنه مراسلة نفسه
        if product.user_id == user.id:
            flash('لا يمكنك مراسلة نفسك!', 'error')
            return redirect(url_for('product_detail', product_id=product_id))
        other_user = product.owner
    
    # الحصول على جميع الرسائل بين المستخدمين حول هذا المنتج
    messages = Message.query.filter(
        ((Message.sender_id == user.id) & (Message.receiver_id == other_user.id)) |
        ((Message.sender_id == other_user.id) & (Message.receiver_id == user.id)),
        Message.product_id == product_id
    ).order_by(Message.created_at.asc()).all()
    
    # تحديد الرسائل كمقروءة
    for msg in messages:
        if msg.receiver_id == user.id and not msg.is_read:
            msg.is_read = True
    db.session.commit()
    
    return render_template('chat.html', product=product, seller=other_user, messages=messages)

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

@app.route('/get-messages/<int:product_id>/<int:other_user_id>')
def get_messages(product_id, other_user_id):
    """API لجلب الرسائل الجديدة بدون تحديث الصفحة"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'غير مصرح'}), 401
    
    after_id = request.args.get('after', 0, type=int)
    
    # جلب الرسائل الجديدة فقط
    messages = Message.query.filter(
        ((Message.sender_id == user.id) & (Message.receiver_id == other_user_id)) |
        ((Message.sender_id == other_user_id) & (Message.receiver_id == user.id)),
        Message.product_id == product_id,
        Message.id > after_id
    ).order_by(Message.created_at.asc()).all()
    
    # تحديد الرسائل كمقروءة
    for msg in messages:
        if msg.receiver_id == user.id and not msg.is_read:
            msg.is_read = True
    db.session.commit()
    
    # تحويل الرسائل إلى JSON
    messages_data = []
    for msg in messages:
        messages_data.append({
            'id': msg.id,
            'message': msg.message,
            'sender_id': msg.sender_id,
            'receiver_id': msg.receiver_id,
            'image_path': msg.image_path,
            'created_at': msg.created_at.isoformat(),
            'is_read': msg.is_read
        })
    
    return jsonify({'messages': messages_data})

@app.route('/my-products')
def my_products():
    """منتجاتي"""
    user = get_current_user()
    if not user:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    products = Product.query.filter_by(user_id=user.id).order_by(Product.created_at.desc()).all()
    return render_template('my_products.html', products=products)

@app.route('/delete-product/<int:product_id>', methods=['POST'])
def delete_product(product_id):
    """حذف منتج"""
    user = get_current_user()
    if not user:
        flash('يجب تسجيل الدخول أولاً', 'error')
        return redirect(url_for('login'))
    
    product = Product.query.get_or_404(product_id)
    
    if product.user_id != user.id:
        flash('ليس لديك صلاحية لحذف هذا المنتج', 'error')
        return redirect(url_for('index'))
    
    # حذف الصور
    if product.images:
        for image in product.images.split(','):
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], image)
            if os.path.exists(image_path):
                os.remove(image_path)
    
    db.session.delete(product)
    db.session.commit()
    
    flash('تم حذف المنتج بنجاح', 'success')
    return redirect(url_for('my_products'))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return '<h1 style="text-align:center; color:red;">خطأ في الخادم 500</h1>', 500




@app.route('/api/nearby-products')
def api_nearby_products():
    """API لجلب المنتجات حسب الموقع"""
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    radius = request.args.get('radius', 50, type=float)
    query = request.args.get('q', '')
    
    if not lat or not lng:
        return jsonify({'error': 'الموقع مطلوب'}), 400
    
    import math
    def haversine(lat1, lon1, lat2, lon2):
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        return R * 2 * math.asin(math.sqrt(a))
    
    products = Product.query.all()
    if query:
        products = [p for p in products if query.lower() in p.title.lower() or query.lower() in p.description.lower()]
    
    result = []
    for p in products:
        if p.latitude and p.longitude:
            dist = haversine(lat, lng, p.latitude, p.longitude)
            if dist <= radius:
                result.append({
                    'id': p.id,
                    'title': p.title,
                    'price': p.price,
                    'currency': p.get_currency_symbol(),
                    'location': p.location,
                    'lat': p.latitude,
                    'lng': p.longitude,
                    'distance': round(dist, 1),
                    'image': url_for('static', filename='uploads/' + p.get_first_image(), _external=False),
                    'condition': p.condition,
                    'status': p.status,
                })
    
    result.sort(key=lambda x: x['distance'])
    return jsonify({'products': result, 'total': len(result)})

@app.route('/api/mark-read/<int:product_id>/<int:other_user_id>', methods=['POST'])
def api_mark_read(product_id, other_user_id):
    """تعليم رسائل محادثة معينة كمقروءة"""
    user = get_current_user()
    if not user:
        return jsonify({'ok': False}), 401
    Message.query.filter_by(
        receiver_id=user.id,
        sender_id=other_user_id,
        product_id=product_id,
        is_read=False
    ).update({'is_read': True})
    db.session.commit()
    return jsonify({'ok': True})

@app.route('/api/conversations')
def api_conversations():
    """API لتحديث المحادثات في الوقت الفعلي"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'غير مصرح', 'logged_in': False}), 401
    
    sent_messages = Message.query.filter_by(sender_id=user.id).all()
    received_messages = Message.query.filter_by(receiver_id=user.id).all()
    
    conversations_dict = {}
    for msg in sent_messages + received_messages:
        other_user_id = msg.receiver_id if msg.sender_id == user.id else msg.sender_id
        key = (msg.product_id, other_user_id)
        
        if key not in conversations_dict:
            other_user = User.query.get(other_user_id)
            product = Product.query.get(msg.product_id)
            conversations_dict[key] = {
                'product_id': msg.product_id,
                'product_title': product.title[:50] if product else '',
                'other_user_id': other_user_id,
                'other_user_name': other_user.username if other_user else '',
                'other_user_initial': other_user.username[0].upper() if other_user else '?',
                'last_message': msg.message or '',
                'last_message_time': msg.created_at.strftime('%H:%M'),
                'last_message_date': msg.created_at.isoformat(),
                'unread_count': 0
            }
        else:
            if msg.created_at > datetime.fromisoformat(conversations_dict[key]['last_message_date']):
                conversations_dict[key]['last_message'] = msg.message or ''
                conversations_dict[key]['last_message_time'] = msg.created_at.strftime('%H:%M')
                conversations_dict[key]['last_message_date'] = msg.created_at.isoformat()
        
        if msg.receiver_id == user.id and not msg.is_read:
            conversations_dict[key]['unread_count'] += 1
    
    conversations = list(conversations_dict.values())
    conversations.sort(key=lambda x: x['last_message_date'], reverse=True)
    
    return jsonify({'conversations': conversations, 'logged_in': True})

@app.route('/api/unread-count')
def api_unread_count():
    """API للحصول على عدد الرسائل غير المقروءة - للتحديث التلقائي"""
    user = get_current_user()
    if not user:
        return jsonify({'count': 0, 'logged_in': False})
    count = Message.query.filter_by(receiver_id=user.id, is_read=False).count()
    return jsonify({'count': count, 'logged_in': True})

# إضافة المستخدم الحالي للقوالب
@app.context_processor
def inject_user():
    user = get_current_user()
    unread_count = 0
    if user:
        unread_count = Message.query.filter_by(receiver_id=user.id, is_read=False).count()
    return dict(current_user=user, unread_count=unread_count)

# ==================== بدء التشغيل ====================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ تم إنشاء قاعدة البيانات بنجاح!")
        
        # إضافة الفئات إذا لم تكن موجودة
        if Category.query.count() == 0:
            categories = [
                Category(name='electronics', name_ar='إلكترونيات', icon='laptop'),
                Category(name='vehicles', name_ar='سيارات ومركبات', icon='car'),
                Category(name='furniture', name_ar='أثاث', icon='couch'),
                Category(name='clothing', name_ar='ملابس', icon='shirt'),
                Category(name='real-estate', name_ar='عقارات', icon='home'),
                Category(name='sports', name_ar='رياضة', icon='football'),
                Category(name='books', name_ar='كتب', icon='book'),
                Category(name='toys', name_ar='ألعاب', icon='gamepad'),
                Category(name='other', name_ar='أخرى', icon='box')
            ]
            
            for category in categories:
                db.session.add(category)
            
            db.session.commit()
            print("✅ تم إضافة الفئات الأساسية!")
        
        # إضافة مستخدم تجريبي إذا لم يكن موجوداً
        if User.query.count() == 0:
            admin = User(
                username='admin',
                email='admin@marketplace.dz',
                phone='0123456789',
                location='الجزائر'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ تم إنشاء مستخدم تجريبي: admin / admin123")
    
    print("\n" + "="*60)
    print("🚀 VELMORA يعمل الآن!")
    print("="*60)
    print("\n📱 افتح على الكمبيوتر:")
    print("   → http://127.0.0.1:5000")
    print("   → http://localhost:5000")
    print("\n📱 افتح على الموبايل (نفس الشبكة):")
    print("   → http://192.168.100.11:5000")
    print("\n🌐 للحصول على نطاق مخصص:")
    print("   → اقرأ: CUSTOM_DOMAIN_GUIDE.md")
    print("\n💡 نصيحة: لتشغيل بدون :5000")
    print("   شغّل كمسؤول: sudo python app.py")
    print("="*60 + "\n")
    
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)
