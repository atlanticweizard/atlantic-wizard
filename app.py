import os
import hashlib
import uuid
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash

from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'atlantic-wizard-secret-key-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# PayU Configuration
PAYU_MERCHANT_KEY = os.environ.get('PAYU_MERCHANT_KEY', 'cLHbnq')
PAYU_MERCHANT_SALT = os.environ.get('PAYU_MERCHANT_SALT', 'gAATiDecGQBQbSmQnl2yViES9dsEI050')
PAYU_MODE = os.environ.get('PAYU_MODE', 'TEST')

# PayU URLs
PAYU_TEST_URL = 'https://test.payu.in/_payment'
PAYU_LIVE_URL = 'https://secure.payu.in/_payment'

def get_base_url():
    # In Replit dev environment, use the actual request host for callbacks
    # This ensures PayU redirects back to Replit preview, not production
    replit_dev_domain = os.environ.get('REPLIT_DEV_DOMAIN')
    if replit_dev_domain and 'replit' in request.host:
        return f'https://{replit_dev_domain}'
    
    # In production, use the configured BASE_URL
    base_url = os.environ.get('BASE_URL')
    if base_url:
        return base_url.rstrip('/')
    return request.host_url.rstrip('/')

# Admin password
ADMIN_PASSWORD = 'vejHwjb7282#@'

# Database Models
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    txnid = db.Column(db.String(100), unique=True, nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    product = db.relationship('Product', backref='orders')
    customer_name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Helper Functions
def generate_txnid():
    return 'TXN' + uuid.uuid4().hex[:12].upper()

def generate_payu_hash(key, txnid, amount, productinfo, firstname, email, salt):
    hash_string = f"{key}|{txnid}|{amount}|{productinfo}|{firstname}|{email}|||||||||||{salt}"
    return hashlib.sha512(hash_string.encode('utf-8')).hexdigest().lower()

def verify_payu_hash(params, salt):
    status = params.get('status', '')
    email = params.get('email', '')
    firstname = params.get('firstname', '')
    productinfo = params.get('productinfo', '')
    amount = params.get('amount', '')
    txnid = params.get('txnid', '')
    key = params.get('key', '')
    additional = params.get('additionalCharges', '')
    received_hash = params.get('hash', '')
    
    if additional:
        hash_string = f"{additional}|{salt}|{status}|||||||||||{email}|{firstname}|{productinfo}|{amount}|{txnid}|{key}"
    else:
        hash_string = f"{salt}|{status}|||||||||||{email}|{firstname}|{productinfo}|{amount}|{txnid}|{key}"
    
    calculated_hash = hashlib.sha512(hash_string.encode('utf-8')).hexdigest().lower()
    return calculated_hash == received_hash

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

def seed_products():
    if Product.query.count() == 0:
        products = [
            {
                'name': 'Royal Velvet Blazer',
                'description': 'Exquisite navy velvet blazer with gold button accents. Perfect for formal occasions and evening events. Crafted from premium Italian velvet with silk lining.',
                'price': 24999.00,
                'image': 'https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=800&q=80&fit=crop&auto=format.jpg'
            },
            {
                'name': 'Silk Ivory Shirt',
                'description': 'Luxurious 100% pure silk shirt in classic ivory. Features mother-of-pearl buttons and French cuffs. A timeless piece for the discerning gentleman.',
                'price': 8999.00,
                'image': 'https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=800&q=80&fit=crop&auto=format.jpg'
            },
            {
                'name': 'Cashmere Overcoat',
                'description': 'Premium Scottish cashmere overcoat in charcoal grey. Double-breasted design with horn buttons. Exceptionally warm and elegantly tailored.',
                'price': 45999.00,
                'image': 'https://images.unsplash.com/photo-1544022613-e87ca75a784a?w=800&q=80&fit=crop&auto=format.jpg'
            },
            {
                'name': 'Gold Embroidered Sherwani',
                'description': 'Magnificent black sherwani with intricate gold zari embroidery. Perfect for weddings and grand celebrations. Includes matching pocket square.',
                'price': 35999.00,
                'image': 'https://images.unsplash.com/photo-1610652492500-ded49ceeb378?w=800&q=80&fit=crop&auto=format.jpg'
            },
            {
                'name': 'Italian Leather Jacket',
                'description': 'Handcrafted Italian leather jacket in deep burgundy. Buttery soft lambskin with quilted lining. A statement piece for the modern aristocrat.',
                'price': 52999.00,
                'image': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=800&q=80&fit=crop&auto=format.jpg'
            },
            {
                'name': 'Merino Wool Tuxedo',
                'description': 'Classic black tuxedo crafted from superfine merino wool. Satin peak lapels and covered buttons. Includes matching trousers with satin stripe.',
                'price': 38999.00,
                'image': 'https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=800&q=80&fit=crop&auto=format.jpg'
            }
        ]
        for p in products:
            product = Product(**p)
            db.session.add(product)
        db.session.commit()

# Routes
@app.route('/')
def landing():
    featured_products = Product.query.order_by(Product.created_at.desc()).limit(3).all()
    return render_template('landing.html', products=featured_products)

@app.route('/products')
def products():
    all_products = Product.query.order_by(Product.created_at.desc()).limit(6).all()
    return render_template('products.html', products=all_products)

@app.route('/product/<int:id>')
def product_detail(id):
    product = Product.query.get_or_404(id)
    return render_template('product_detail.html', product=product)

@app.route('/checkout/<int:product_id>', methods=['GET', 'POST'])
def checkout(product_id):
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        customer_name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        
        txnid = generate_txnid()
        amount = str(product.price)
        
        order = Order(
            txnid=txnid,
            product_id=product.id,
            customer_name=customer_name,
            email=email,
            phone=phone,
            address=address,
            amount=product.price,
            status='Pending'
        )
        db.session.add(order)
        db.session.commit()
        
        payu_hash = generate_payu_hash(
            PAYU_MERCHANT_KEY,
            txnid,
            amount,
            product.name,
            customer_name,
            email,
            PAYU_MERCHANT_SALT
        )
        
        payu_url = PAYU_TEST_URL if PAYU_MODE == 'TEST' else PAYU_LIVE_URL
        base_url = get_base_url()
        surl = base_url + '/payment_success'
        furl = base_url + '/payment_failure'
        
        payu_data = {
            'key': PAYU_MERCHANT_KEY,
            'txnid': txnid,
            'amount': amount,
            'productinfo': product.name,
            'firstname': customer_name,
            'email': email,
            'phone': phone,
            'surl': surl,
            'furl': furl,
            'hash': payu_hash
        }
        
        return render_template('payu_redirect.html', payu_url=payu_url, payu_data=payu_data)
    
    return render_template('checkout.html', product=product)

@app.route('/payment_success', methods=['POST'])
def payment_success():
    order = None
    success = False
    if verify_payu_hash(request.form, PAYU_MERCHANT_SALT):
        txnid = request.form.get('txnid')
        order = Order.query.filter_by(txnid=txnid).first()
        if order:
            order.status = 'Paid'
            db.session.commit()
            success = True
    return render_template('payment_result.html', success=success, order=order)

@app.route('/payment_failure', methods=['POST'])
def payment_failure():
    txnid = request.form.get('txnid')
    order = Order.query.filter_by(txnid=txnid).first()
    if order:
        order.status = 'Failed'
        db.session.commit()
    message = 'Your payment could not be processed. Please try again or use a different payment method.'
    return render_template('payment_result.html', success=False, order=order, message=message)

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/policy')
def policy():
    return render_template('policy.html')

# Admin Routes
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_panel'))
    if request.method == 'POST':
        password = request.form.get('password')
        if password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session.permanent = True
            return redirect(url_for('admin_panel'))
        flash('Invalid password', 'error')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.clear()
    return redirect(url_for('landing'))

@app.route('/admin/panel')
@admin_required
def admin_panel():
    products = Product.query.order_by(Product.created_at.desc()).all()
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin_panel.html', products=products, orders=orders)

@app.route('/admin/product/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        product = Product(
            name=request.form.get('name'),
            description=request.form.get('description'),
            price=float(request.form.get('price')),
            image=request.form.get('image')
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully', 'success')
        return redirect(url_for('admin_panel'))
    return render_template('add_product.html')

@app.route('/admin/product/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price'))
        product.image = request.form.get('image')
        db.session.commit()
        flash('Product updated successfully', 'success')
        return redirect(url_for('admin_panel'))
    return render_template('edit_product.html', product=product)

@app.route('/admin/product/delete/<int:id>')
@admin_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully', 'success')
    return redirect(url_for('admin_panel'))

# Initialize database
with app.app_context():
    db.create_all()
    seed_products()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
