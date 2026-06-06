#!/usr/bin/env python3
"""
VendorBridge - Full Procurement & Vendor Management ERP
Flask + SQLite + Tailwind (CDN) + Jinja2
Hackathon Ready | Odoo-inspired UI/UX
"""

from flask import (
    Flask, render_template, request, redirect, url_for, 
    session, flash, jsonify, g, abort
)
import sqlite3
import os
from datetime import datetime, timedelta
from functools import wraps
import hashlib
import json

# ====================== CONFIG ======================
app = Flask(__name__, instance_relative_config=True)
app.config['SECRET_KEY'] = 'vendorbridge-hackathon-secret-key-2026'
app.config['DATABASE'] = os.path.join(app.instance_path, 'vendorbridge.db')
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=8)

# Ensure instance folder exists
os.makedirs(app.instance_path, exist_ok=True)
print("✅ Instance folder created at:", app.instance_path)

# ====================== DB HELPERS ======================
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

app.teardown_appcontext(close_db)

def init_db():
    db = get_db()
    cursor = db.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'procurement_officer', 'manager', 'vendor')),
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Vendors table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vendors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            gst_number TEXT,
            category TEXT,
            status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Inactive', 'Blacklisted')),
            address TEXT,
            rating REAL DEFAULT 4.5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # RFQs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rfqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            quantity INTEGER NOT NULL,
            unit TEXT DEFAULT 'Units',
            deadline DATE NOT NULL,
            status TEXT DEFAULT 'Open' CHECK(status IN ('Open', 'Closed', 'Awarded', 'Cancelled')),
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
    ''')
    
    # Quotations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quotations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rfq_id INTEGER NOT NULL,
            vendor_id INTEGER NOT NULL,
            price REAL NOT NULL,
            delivery_days INTEGER NOT NULL,
            notes TEXT,
            status TEXT DEFAULT 'Submitted' CHECK(status IN ('Submitted', 'Selected', 'Rejected')),
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (rfq_id) REFERENCES rfqs(id),
            FOREIGN KEY (vendor_id) REFERENCES vendors(id)
        )
    ''')
    
    # Purchase Orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_number TEXT UNIQUE NOT NULL,
            rfq_id INTEGER,
            quotation_id INTEGER,
            vendor_id INTEGER,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'Issued' CHECK(status IN ('Issued', 'Confirmed', 'Delivered', 'Cancelled')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (rfq_id) REFERENCES rfqs(id),
            FOREIGN KEY (quotation_id) REFERENCES quotations(id),
            FOREIGN KEY (vendor_id) REFERENCES vendors(id)
        )
    ''')
    
    # Invoices table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            po_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            tax REAL NOT NULL,
            total REAL NOT NULL,
            status TEXT DEFAULT 'Generated' CHECK(status IN ('Generated', 'Sent', 'Paid')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (po_id) REFERENCES purchase_orders(id)
        )
    ''')
    
    # Approvals table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS approvals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rfq_id INTEGER,
            quotation_id INTEGER,
            approver_id INTEGER,
            status TEXT DEFAULT 'Pending' CHECK(status IN ('Pending', 'Approved', 'Rejected')),
            remarks TEXT,
            approved_at TIMESTAMP,
            FOREIGN KEY (rfq_id) REFERENCES rfqs(id),
            FOREIGN KEY (quotation_id) REFERENCES quotations(id),
            FOREIGN KEY (approver_id) REFERENCES users(id)
        )
    ''')
    
    # Activity Logs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    db.commit()

def seed_demo_data():
    db = get_db()
    cursor = db.cursor()
    
    # Check if already seeded
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] > 0:
        return
    
    # Hash function for demo (in prod use werkzeug.security.generate_password_hash)
    def hash_pw(pw):
        return hashlib.sha256(pw.encode()).hexdigest()
    
    # Users
    users = [
        ('Admin User', 'admin@vendorbridge.com', hash_pw('admin123'), 'admin', '9876543210'),
        ('Procurement Officer', 'officer@vendorbridge.com', hash_pw('officer123'), 'procurement_officer', '9876543211'),
        ('Manager Approver', 'manager@vendorbridge.com', hash_pw('manager123'), 'manager', '9876543212'),
        ('Acme Corp Vendor', 'vendor1@acme.com', hash_pw('vendor123'), 'vendor', '9876543213'),
        ('TechSupply Vendor', 'vendor2@techsupply.com', hash_pw('vendor123'), 'vendor', '9876543214'),
    ]
    cursor.executemany(
        "INSERT INTO users (name, email, password, role, phone) VALUES (?, ?, ?, ?, ?)",
        users
    )
    
    # Vendors
    vendors = [
        ('Acme Corporation', 'vendor1@acme.com', '9876543213', 'GSTIN29ABCDE1234F1Z5', 'Electronics', 'Active', '123 Industrial Area, Surat, Gujarat', 4.8),
        ('TechSupply Solutions', 'vendor2@techsupply.com', '9876543214', 'GSTIN27FGHIJ5678K2L9', 'Hardware', 'Active', '456 Tech Park, Ahmedabad, Gujarat', 4.2),
        ('Global Parts Ltd', 'vendor3@globalparts.com', '9876543215', 'GSTIN24MNOPQ9012R3S6', 'Mechanical', 'Active', '789 Manufacturing Hub, Vadodara', 4.5),
    ]
    cursor.executemany(
        "INSERT INTO vendors (name, email, phone, gst_number, category, status, address, rating) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        vendors
    )
    
    # RFQs
    rfqs = [
        ('Laptop Procurement - Q2 2026', 'Procurement of 25 high-performance laptops for development team. Must include 16GB RAM, 512GB SSD, Intel i7 or equivalent.', 25, 'Laptops', (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d'), 'Open', 2),
        ('Office Furniture - Desks & Chairs', 'Ergonomic office desks (50 units) and chairs (100 units) for new floor expansion.', 150, 'Units', (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'), 'Open', 2),
        ('Network Switches & Cables', 'Procure 10 managed Gigabit switches and 500m Cat6 cables for IT infrastructure upgrade.', 10, 'Switches', (datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d'), 'Open', 2),
    ]
    cursor.executemany(
        "INSERT INTO rfqs (title, description, quantity, unit, deadline, status, created_by) VALUES (?, ?, ?, ?, ?, ?, ?)",
        rfqs
    )
    
    # Some Quotations (for RFQ 1)
    quotations = [
        (1, 1, 125000.00, 14, 'Includes 3-year warranty and free shipping. Bulk discount applied.', 'Submitted'),
        (1, 2, 118500.00, 21, 'Standard warranty. Delivery in phases possible.', 'Submitted'),
        (1, 3, 132000.00, 10, 'Premium brand with extended support. Fastest delivery.', 'Submitted'),
        (2, 1, 185000.00, 7, 'Premium ergonomic range. Assembly included.', 'Submitted'),
    ]
    cursor.executemany(
        "INSERT INTO quotations (rfq_id, vendor_id, price, delivery_days, notes, status) VALUES (?, ?, ?, ?, ?, ?)",
        quotations
    )
    
    # Sample Approval for one quotation
    cursor.execute("""
        INSERT INTO approvals (rfq_id, quotation_id, approver_id, status, remarks, approved_at)
        VALUES (1, 2, 3, 'Approved', 'Best value for money and reasonable delivery. Selected TechSupply.', ?)
    """, (datetime.now().isoformat(),))
    
    # Sample PO
    cursor.execute("""
        INSERT INTO purchase_orders (po_number, rfq_id, quotation_id, vendor_id, total_amount, status)
        VALUES ('PO-2026-0001', 1, 2, 2, 118500.00, 'Issued')
    """)
    
    # Sample Invoice
    cursor.execute("""
        INSERT INTO invoices (invoice_number, po_id, amount, tax, total, status)
        VALUES ('INV-2026-0001', 1, 118500.00, 21330.00, 139830.00, 'Generated')
    """)
    
    # Activity Logs
    logs = [
        (2, 'RFQ Created', 'Created RFQ #1: Laptop Procurement - Q2 2026'),
        (1, 'Vendor Registered', 'New vendor Acme Corporation registered'),
        (4, 'Quotation Submitted', 'Submitted quotation for RFQ #1 at ₹1,25,000'),
        (3, 'Quotation Approved', 'Approved quotation #2 from TechSupply for RFQ #1'),
        (2, 'Purchase Order Generated', 'Generated PO-2026-0001 for RFQ #1'),
        (2, 'Invoice Generated', 'Generated INV-2026-0001 for PO-2026-0001'),
    ]
    cursor.executemany(
        "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
        logs
    )
    
    db.commit()
    print("✅ Demo data seeded successfully!")

# ====================== AUTH DECORATORS ======================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_role' not in session or session['user_role'] not in roles:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ====================== CONTEXT PROCESSOR ======================
@app.context_processor
def inject_user():
    if 'user_id' in session:
        return {
            'current_user': {
                'id': session.get('user_id'),
                'name': session.get('user_name'),
                'email': session.get('user_email'),
                'role': session.get('user_role')
            }
        }
    return {'current_user': None}

# ====================== ROUTES ======================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('login.html')
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        
        if user and user['password'] == hashlib.sha256(password.encode()).hexdigest():
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['user_role'] = user['role']
            session.permanent = True
            
            # Log activity
            cursor.execute(
                "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
                (user['id'], 'User Login', f'Logged in as {user["role"]}')
            )
            db.commit()
            
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role', 'vendor')
        phone = request.form.get('phone', '').strip()
        
        if not all([name, email, password]):
            flash('Name, email and password are required.', 'danger')
            return render_template('login.html', show_signup=True)
        
        db = get_db()
        cursor = db.cursor()
        
        try:
            hashed = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute(
                "INSERT INTO users (name, email, password, role, phone) VALUES (?, ?, ?, ?, ?)",
                (name, email, hashed, role, phone)
            )
            db.commit()
            
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered. Please login or use different email.', 'danger')
    
    return render_template('login.html', show_signup=True)

@app.route('/logout')
def logout():
    if 'user_id' in session:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
            (session['user_id'], 'User Logout', 'Logged out')
        )
        db.commit()
    
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    cursor = db.cursor()
    
    # Stats
    cursor.execute("SELECT COUNT(*) FROM vendors WHERE status = 'Active'")
    active_vendors = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM rfqs WHERE status = 'Open'")
    active_rfqs = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM approvals WHERE status = 'Pending'")
    pending_approvals = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM purchase_orders")
    total_pos = cursor.fetchone()[0]
    
    # Recent items
    cursor.execute("""
        SELECT rfqs.*, users.name as creator_name 
        FROM rfqs 
        LEFT JOIN users ON rfqs.created_by = users.id 
        ORDER BY rfqs.created_at DESC LIMIT 5
    """)
    recent_rfqs = cursor.fetchall()
    
    cursor.execute("""
        SELECT activity_logs.*, users.name as user_name 
        FROM activity_logs 
        LEFT JOIN users ON activity_logs.user_id = users.id 
        ORDER BY timestamp DESC LIMIT 8
    """)
    recent_logs = cursor.fetchall()
    
    # Recent Purchase Orders
    cursor.execute("""
        SELECT purchase_orders.*, vendors.name as vendor_name
        FROM purchase_orders
        LEFT JOIN vendors ON purchase_orders.vendor_id = vendors.id
        ORDER BY purchase_orders.created_at DESC LIMIT 4
    """)
    recent_pos = cursor.fetchall()
    
    # Recent Invoices
    cursor.execute("""
        SELECT invoices.*, purchase_orders.po_number
        FROM invoices
        LEFT JOIN purchase_orders ON invoices.po_id = purchase_orders.id
        ORDER BY invoices.created_at DESC LIMIT 4
    """)
    recent_invoices = cursor.fetchall()
    
    # Role-specific quick stats
    user_role = session.get('user_role')
    
    return render_template(
        'dashboard.html',
        active_vendors=active_vendors,
        active_rfqs=active_rfqs,
        pending_approvals=pending_approvals,
        total_pos=total_pos,
        recent_rfqs=recent_rfqs,
        recent_logs=recent_logs,
        recent_pos=recent_pos,
        recent_invoices=recent_invoices,
        user_role=user_role
    )

# ====================== VENDORS ======================
@app.route('/vendors')
@login_required
@role_required(['admin', 'procurement_officer', 'manager'])
def vendors():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM vendors ORDER BY created_at DESC")
    vendors_list = cursor.fetchall()
    return render_template('vendors.html', vendors=vendors_list)

@app.route('/vendors/add', methods=['POST'])
@login_required
@role_required(['admin', 'procurement_officer'])
def add_vendor():
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    gst = request.form.get('gst_number')
    category = request.form.get('category')
    address = request.form.get('address')
    
    if not name or not email:
        flash('Name and email are required.', 'danger')
        return redirect(url_for('vendors'))
    
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("""
            INSERT INTO vendors (name, email, phone, gst_number, category, address)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, phone, gst, category, address))
        db.commit()
        
        # Log
        cursor.execute(
            "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
            (session['user_id'], 'Vendor Registered', f'New vendor: {name}')
        )
        db.commit()
        
        flash(f'Vendor "{name}" registered successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('A vendor with this email may already exist.', 'danger')
    
    return redirect(url_for('vendors'))

@app.route('/vendors/<int:vendor_id>/toggle', methods=['POST'])
@login_required
@role_required(['admin', 'procurement_officer'])
def toggle_vendor_status(vendor_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT status FROM vendors WHERE id = ?", (vendor_id,))
    current = cursor.fetchone()[0]
    new_status = 'Inactive' if current == 'Active' else 'Active'
    
    cursor.execute("UPDATE vendors SET status = ? WHERE id = ?", (new_status, vendor_id))
    db.commit()
    
    flash(f'Vendor status updated to {new_status}.', 'success')
    return redirect(url_for('vendors'))

# ====================== RFQs ======================
@app.route('/rfqs')
@login_required
def rfqs():
    db = get_db()
    cursor = db.cursor()
    
    user_role = session.get('user_role')
    user_id = session.get('user_id')
    
    if user_role == 'vendor':
        # Vendors see RFQs they can quote on (all open ones for simplicity)
        cursor.execute("""
            SELECT rfqs.*, users.name as creator 
            FROM rfqs 
            LEFT JOIN users ON rfqs.created_by = users.id 
            WHERE rfqs.status = 'Open'
            ORDER BY rfqs.deadline ASC
        """)
    else:
        cursor.execute("""
            SELECT rfqs.*, users.name as creator 
            FROM rfqs 
            LEFT JOIN users ON rfqs.created_by = users.id 
            ORDER BY rfqs.created_at DESC
        """)
    
    rfq_list = cursor.fetchall()
    return render_template('rfqs.html', rfqs=rfq_list, user_role=user_role)

@app.route('/rfqs/create', methods=['GET', 'POST'])
@login_required
@role_required(['procurement_officer', 'admin'])
def create_rfq():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        quantity = request.form.get('quantity', type=int)
        unit = request.form.get('unit', 'Units')
        deadline = request.form.get('deadline')
        
        if not all([title, quantity, deadline]):
            flash('Title, quantity and deadline are required.', 'danger')
            return render_template('rfqs.html', create_mode=True)
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO rfqs (title, description, quantity, unit, deadline, created_by)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (title, description, quantity, unit, deadline, session['user_id']))
        db.commit()
        
        rfq_id = cursor.lastrowid
        
        cursor.execute(
            "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
            (session['user_id'], 'RFQ Created', f'Created RFQ #{rfq_id}: {title}')
        )
        db.commit()
        
        flash('RFQ created successfully!', 'success')
        return redirect(url_for('rfqs'))
    
    return render_template('rfqs.html', create_mode=True)

@app.route('/rfq/<int:rfq_id>')
@login_required
def rfq_detail(rfq_id):
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT rfqs.*, users.name as creator 
        FROM rfqs LEFT JOIN users ON rfqs.created_by = users.id 
        WHERE rfqs.id = ?
    """, (rfq_id,))
    rfq = cursor.fetchone()
    
    if not rfq:
        abort(404)
    
    # Get quotations for this RFQ
    cursor.execute("""
        SELECT quotations.*, vendors.name as vendor_name, vendors.rating
        FROM quotations 
        JOIN vendors ON quotations.vendor_id = vendors.id 
        WHERE quotations.rfq_id = ?
        ORDER BY quotations.price ASC
    """, (rfq_id,))
    quotations = cursor.fetchall()
    
    # Check if current user (vendor) has already quoted
    user_role = session.get('user_role')
    user_id = session.get('user_id')
    my_quotation = None
    if user_role == 'vendor':
        # Find vendor id for this user email (simplified)
        cursor.execute("SELECT id FROM vendors WHERE email = ?", (session.get('user_email'),))
        vendor_row = cursor.fetchone()
        if vendor_row:
            cursor.execute("SELECT * FROM quotations WHERE rfq_id = ? AND vendor_id = ?", (rfq_id, vendor_row[0]))
            my_quotation = cursor.fetchone()
    
    return render_template(
        'rfqs.html', 
        rfq=rfq, 
        quotations=quotations, 
        my_quotation=my_quotation,
        detail_mode=True,
        user_role=user_role
    )

# ====================== QUOTATIONS ======================
@app.route('/quotations/submit/<int:rfq_id>', methods=['POST'])
@login_required
@role_required(['vendor'])
def submit_quotation(rfq_id):
    price = request.form.get('price', type=float)
    delivery_days = request.form.get('delivery_days', type=int)
    notes = request.form.get('notes', '')
    
    if not price or not delivery_days:
        flash('Price and delivery days are required.', 'danger')
        return redirect(url_for('rfq_detail', rfq_id=rfq_id))
    
    db = get_db()
    cursor = db.cursor()
    
    # Get vendor id from email
    cursor.execute("SELECT id FROM vendors WHERE email = ?", (session.get('user_email'),))
    vendor = cursor.fetchone()
    if not vendor:
        flash('Vendor profile not found. Please contact admin.', 'danger')
        return redirect(url_for('rfqs'))
    
    vendor_id = vendor[0]
    
    # Check if already submitted
    cursor.execute("SELECT id FROM quotations WHERE rfq_id = ? AND vendor_id = ?", (rfq_id, vendor_id))
    existing = cursor.fetchone()
    
    if existing:
        # Update existing
        cursor.execute("""
            UPDATE quotations 
            SET price = ?, delivery_days = ?, notes = ?, submitted_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (price, delivery_days, notes, existing[0]))
        action = 'Quotation Updated'
    else:
        # Insert new
        cursor.execute("""
            INSERT INTO quotations (rfq_id, vendor_id, price, delivery_days, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (rfq_id, vendor_id, price, delivery_days, notes))
        action = 'Quotation Submitted'
    
    db.commit()
    
    cursor.execute(
        "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
        (session['user_id'], action, f'For RFQ #{rfq_id} at ₹{price:,.2f}')
    )
    db.commit()
    
    flash('Quotation submitted/updated successfully!', 'success')
    return redirect(url_for('rfq_detail', rfq_id=rfq_id))

@app.route('/quotations/compare/<int:rfq_id>')
@login_required
@role_required(['procurement_officer', 'admin', 'manager'])
def compare_quotations(rfq_id):
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("SELECT * FROM rfqs WHERE id = ?", (rfq_id,))
    rfq = cursor.fetchone()
    
    cursor.execute("""
        SELECT quotations.*, vendors.name as vendor_name, vendors.rating, vendors.gst_number
        FROM quotations 
        JOIN vendors ON quotations.vendor_id = vendors.id 
        WHERE quotations.rfq_id = ?
        ORDER BY quotations.price ASC
    """, (rfq_id,))
    quotations = cursor.fetchall()
    
    return render_template('quotations.html', rfq=rfq, quotations=quotations, compare_mode=True)

# ====================== APPROVALS ======================
@app.route('/approvals')
@login_required
@role_required(['manager', 'admin'])
def approvals():
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT approvals.*, 
               rfqs.title as rfq_title,
               quotations.price,
               vendors.name as vendor_name,
               users.name as approver_name
        FROM approvals
        LEFT JOIN rfqs ON approvals.rfq_id = rfqs.id
        LEFT JOIN quotations ON approvals.quotation_id = quotations.id
        LEFT JOIN vendors ON quotations.vendor_id = vendors.id
        LEFT JOIN users ON approvals.approver_id = users.id
        ORDER BY approvals.approved_at DESC NULLS LAST, approvals.id DESC
    """)
    approval_list = cursor.fetchall()
    
    return render_template('approvals.html', approvals=approval_list)

@app.route('/approvals/process/<int:approval_id>', methods=['POST'])
@login_required
@role_required(['manager', 'admin'])
def process_approval(approval_id):
    action = request.form.get('action')  # approve or reject
    remarks = request.form.get('remarks', '')
    
    if action not in ['approve', 'reject']:
        flash('Invalid action.', 'danger')
        return redirect(url_for('approvals'))
    
    db = get_db()
    cursor = db.cursor()
    
    new_status = 'Approved' if action == 'approve' else 'Rejected'
    
    cursor.execute("""
        UPDATE approvals 
        SET status = ?, remarks = ?, approved_at = CURRENT_TIMESTAMP, approver_id = ?
        WHERE id = ?
    """, (new_status, remarks, session['user_id'], approval_id))
    
    # Also update the quotation status
    cursor.execute("SELECT quotation_id, rfq_id FROM approvals WHERE id = ?", (approval_id,))
    row = cursor.fetchone()
    if row:
        quotation_id, rfq_id = row
        q_status = 'Selected' if new_status == 'Approved' else 'Rejected'
        cursor.execute("UPDATE quotations SET status = ? WHERE id = ?", (q_status, quotation_id))
        
        if new_status == 'Approved':
            # Update RFQ status
            cursor.execute("UPDATE rfqs SET status = 'Awarded' WHERE id = ?", (rfq_id,))
    
    db.commit()
    
    cursor.execute(
        "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
        (session['user_id'], f'Quotation {new_status}', f'Approval #{approval_id} - {remarks[:50] if remarks else "No remarks"}')
    )
    db.commit()
    
    flash(f'Quotation {new_status.lower()} successfully!', 'success')
    return redirect(url_for('approvals'))

# ====================== PURCHASE ORDERS & INVOICES ======================
@app.route('/purchase-orders')
@login_required
def purchase_orders():
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT purchase_orders.*, 
               rfqs.title as rfq_title,
               vendors.name as vendor_name
        FROM purchase_orders
        LEFT JOIN rfqs ON purchase_orders.rfq_id = rfqs.id
        LEFT JOIN vendors ON purchase_orders.vendor_id = vendors.id
        ORDER BY purchase_orders.created_at DESC
    """)
    po_list = cursor.fetchall()
    
    return render_template('purchase_orders.html', pos=po_list)

@app.route('/generate-po/<int:rfq_id>/<int:quotation_id>', methods=['POST'])
@login_required
@role_required(['procurement_officer', 'admin'])
def generate_po(rfq_id, quotation_id):
    db = get_db()
    cursor = db.cursor()
    
    # Get quotation details
    cursor.execute("""
        SELECT quotations.*, vendors.id as vendor_id, vendors.name as vendor_name
        FROM quotations 
        JOIN vendors ON quotations.vendor_id = vendors.id
        WHERE quotations.id = ?
    """, (quotation_id,))
    quot = cursor.fetchone()
    
    if not quot:
        flash('Quotation not found.', 'danger')
        return redirect(url_for('rfqs'))
    
    # Generate PO Number
    po_number = f"PO-2026-{datetime.now().strftime('%m%d%H%M')}"
    
    cursor.execute("""
        INSERT INTO purchase_orders (po_number, rfq_id, quotation_id, vendor_id, total_amount, status)
        VALUES (?, ?, ?, ?, ?, 'Issued')
    """, (po_number, rfq_id, quotation_id, quot['vendor_id'], quot['price']))
    
    po_id = cursor.lastrowid
    db.commit()
    
    cursor.execute(
        "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
        (session['user_id'], 'Purchase Order Generated', f'{po_number} for RFQ #{rfq_id}')
    )
    db.commit()
    
    flash(f'Purchase Order {po_number} generated successfully!', 'success')
    return redirect(url_for('purchase_orders'))

@app.route('/invoice/<int:po_id>')
@login_required
def view_invoice(po_id):
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT invoices.*, purchase_orders.po_number, purchase_orders.total_amount,
               vendors.name as vendor_name, vendors.gst_number, vendors.address,
               rfqs.title as rfq_title
        FROM invoices
        JOIN purchase_orders ON invoices.po_id = purchase_orders.id
        JOIN vendors ON purchase_orders.vendor_id = vendors.id
        JOIN rfqs ON purchase_orders.rfq_id = rfqs.id
        WHERE invoices.po_id = ?
    """, (po_id,))
    invoice = cursor.fetchone()
    
    if not invoice:
        # Auto-generate if not exists (for demo)
        cursor.execute("SELECT * FROM purchase_orders WHERE id = ?", (po_id,))
        po = cursor.fetchone()
        if po:
            inv_number = f"INV-2026-{datetime.now().strftime('%m%d%H%M')}"
            amount = po['total_amount']
            tax = round(amount * 0.18, 2)  # 18% GST
            total = amount + tax
            
            cursor.execute("""
                INSERT INTO invoices (invoice_number, po_id, amount, tax, total)
                VALUES (?, ?, ?, ?, ?)
            """, (inv_number, po_id, amount, tax, total))
            db.commit()
            
            # Re-fetch
            cursor.execute("""
                SELECT invoices.*, purchase_orders.po_number, purchase_orders.total_amount,
                       vendors.name as vendor_name, vendors.gst_number, vendors.address,
                       rfqs.title as rfq_title
                FROM invoices
                JOIN purchase_orders ON invoices.po_id = purchase_orders.id
                JOIN vendors ON purchase_orders.vendor_id = vendors.id
                JOIN rfqs ON purchase_orders.rfq_id = rfqs.id
                WHERE invoices.po_id = ?
            """, (po_id,))
            invoice = cursor.fetchone()
    
    return render_template('purchase_orders.html', invoice=invoice, invoice_mode=True)

@app.route('/send-invoice/<int:invoice_id>', methods=['POST'])
@login_required
def send_invoice(invoice_id):
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("UPDATE invoices SET status = 'Sent' WHERE id = ?", (invoice_id,))
    db.commit()
    
    cursor.execute(
        "INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)",
        (session['user_id'], 'Invoice Sent', f'Invoice #{invoice_id} emailed to vendor (simulated)')
    )
    db.commit()
    
    flash('Invoice sent via email successfully! (Simulated - check activity logs)', 'success')
    return redirect(url_for('purchase_orders'))

# ====================== REPORTS & LOGS ======================
@app.route('/reports')
@login_required
@role_required(['admin', 'manager', 'procurement_officer'])
def reports():
    db = get_db()
    cursor = db.cursor()
    
    # Vendor performance
    cursor.execute("""
        SELECT vendors.name, vendors.rating, 
               COUNT(DISTINCT purchase_orders.id) as total_pos,
               COALESCE(SUM(purchase_orders.total_amount), 0) as total_spent
        FROM vendors
        LEFT JOIN purchase_orders ON vendors.id = purchase_orders.vendor_id
        GROUP BY vendors.id
        ORDER BY total_spent DESC
    """)
    vendor_performance = cursor.fetchall()
    
    # Monthly trends (simple)
    cursor.execute("""
        SELECT strftime('%Y-%m', created_at) as month,
               COUNT(*) as po_count,
               SUM(total_amount) as total_spent
        FROM purchase_orders
        GROUP BY month
        ORDER BY month DESC
        LIMIT 6
    """)
    monthly_trends = cursor.fetchall()
    
    return render_template(
        'reports.html', 
        vendor_performance=vendor_performance,
        monthly_trends=monthly_trends
    )

@app.route('/activity-logs')
@login_required
def activity_logs():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT activity_logs.*, users.name as user_name, users.role
        FROM activity_logs 
        LEFT JOIN users ON activity_logs.user_id = users.id
        ORDER BY timestamp DESC
        LIMIT 50
    """)
    logs = cursor.fetchall()
    return render_template('reports.html', logs=logs, logs_mode=True)

# ====================== API for JS (optional enhancements) ======================
@app.route('/api/stats')
@login_required
def api_stats():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT COUNT(*) FROM vendors WHERE status='Active'")
    vendors = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM rfqs WHERE status='Open'")
    rfqs = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM approvals WHERE status='Pending'")
    pending = cursor.fetchone()[0]
    return jsonify({'active_vendors': vendors, 'active_rfqs': rfqs, 'pending_approvals': pending})

# ====================== MAIN ======================
if __name__ == '__main__':
    with app.app_context():
        init_db()
        seed_demo_data()
    
    print("\n" + "="*60)
    print("🚀 VendorBridge ERP is starting...")
    print("   Open your browser at: http://127.0.0.1:5000")
    print("   Demo logins available in README.md")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
