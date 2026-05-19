import os
import sqlite3
import psycopg2
import json
# pyrefly: ignore [missing-import]
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'super_secret_key_medibay_v2')

DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db_connection():
    try:
        if DATABASE_URL:
            conn = psycopg2.connect(DATABASE_URL)
            return conn
        else:
            db_path = '/tmp/medibay.db' if os.environ.get('VERCEL') else 'medibay.db'
            conn = sqlite3.connect(db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def init_db():
    conn = get_db_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    try:
        # Upgrade Path: Drop old medicines table if it doesn't have the category column
        try:
            cursor.execute('SELECT category FROM medicines LIMIT 1')
        except Exception:
            conn.rollback() # Important for psycopg2
            cursor.execute('DROP TABLE IF EXISTS medicines')
            conn.commit()

        if DATABASE_URL:
            # PostgreSQL syntax
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(255) UNIQUE NOT NULL,
                    mobile VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    is_admin BOOLEAN DEFAULT FALSE
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS medicines (
                    id SERIAL PRIMARY KEY,
                    formula_name VARCHAR(255) NOT NULL,
                    brand_title VARCHAR(255) NOT NULL,
                    category VARCHAR(100) DEFAULT 'General',
                    price_1mg DECIMAL(10, 2) NOT NULL,
                    price_apollo DECIMAL(10, 2) NOT NULL,
                    price_pharmeasy DECIMAL(10, 2) NOT NULL,
                    price_davaindia DECIMAL(10, 2) NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS suggestions (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(255),
                    content TEXT NOT NULL
                )
            ''')
        else:
            # SQLite syntax
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    mobile TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    is_admin BOOLEAN DEFAULT 0
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS medicines (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    formula_name TEXT NOT NULL,
                    brand_title TEXT NOT NULL,
                    category TEXT DEFAULT 'General',
                    price_1mg REAL NOT NULL,
                    price_apollo REAL NOT NULL,
                    price_pharmeasy REAL NOT NULL,
                    price_davaindia REAL NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS suggestions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    content TEXT NOT NULL
                )
            ''')
        
        # Auto-Seed Logic
        cursor.execute('SELECT COUNT(*) FROM medicines')
        med_count = cursor.fetchone()[0]
        if med_count == 0:
            json_path = os.path.join(os.path.dirname(__file__), 'medicines.json')
            if os.path.exists(json_path):
                with open(json_path, 'r') as f:
                    seed_data = json.load(f)
                for med in seed_data:
                    cat = med.get('category', 'General')
                    if DATABASE_URL:
                        cursor.execute(
                            'INSERT INTO medicines (formula_name, brand_title, category, price_1mg, price_apollo, price_pharmeasy, price_davaindia) VALUES (%s, %s, %s, %s, %s, %s, %s)',
                            (med['formula_name'], med['brand_title'], cat, med['price_1mg'], med['price_apollo'], med['price_pharmeasy'], med['price_davaindia'])
                        )
                    else:
                        cursor.execute(
                            'INSERT INTO medicines (formula_name, brand_title, category, price_1mg, price_apollo, price_pharmeasy, price_davaindia) VALUES (?, ?, ?, ?, ?, ?, ?)',
                            (med['formula_name'], med['brand_title'], cat, med['price_1mg'], med['price_apollo'], med['price_pharmeasy'], med['price_davaindia'])
                        )

        conn.commit()
    except Exception as e:
        print(f"Database initialization error: {e}")
    finally:
        cursor.close()
        conn.close()

try:
    init_db()
except Exception as e:
    print(f"Startup DB Error: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/fp', methods=['GET', 'POST'])
def fp():
    conn = get_db_connection()
    if not conn:
        return "Database connection failed", 500
        
    cursor = conn.cursor()
    medicines = []
    
    if request.method == 'POST':
        if 'search_query' in request.form:
            query = request.form.get('search_query', '')
            search_pattern = f"%{query}%"
            try:
                if DATABASE_URL:
                    cursor.execute('SELECT * FROM medicines WHERE formula_name ILIKE %s OR brand_title ILIKE %s', (search_pattern, search_pattern))
                else:
                    cursor.execute('SELECT * FROM medicines WHERE formula_name LIKE ? OR brand_title LIKE ?', (search_pattern, search_pattern))
                
                if DATABASE_URL:
                    cols = [desc[0] for desc in cursor.description]
                    medicines = [dict(zip(cols, row)) for row in cursor.fetchall()]
                else:
                    medicines = [dict(row) for row in cursor.fetchall()]
            except Exception as e:
                flash(f"Search error: {e}", "error")
        elif 'category_filter' in request.form:
            cat = request.form.get('category_filter')
            try:
                if DATABASE_URL:
                    cursor.execute('SELECT * FROM medicines WHERE category = %s', (cat,))
                else:
                    cursor.execute('SELECT * FROM medicines WHERE category = ?', (cat,))
                if DATABASE_URL:
                    cols = [desc[0] for desc in cursor.description]
                    medicines = [dict(zip(cols, row)) for row in cursor.fetchall()]
                else:
                    medicines = [dict(row) for row in cursor.fetchall()]
            except Exception as e:
                flash(f"Filter error: {e}", "error")
        elif 'suggestion_content' in request.form:
            content = request.form.get('suggestion_content')
            username = session.get('username', 'Anonymous')
            try:
                if DATABASE_URL:
                    cursor.execute('INSERT INTO suggestions (username, content) VALUES (%s, %s)', (username, content))
                else:
                    cursor.execute('INSERT INTO suggestions (username, content) VALUES (?, ?)', (username, content))
                conn.commit()
                flash("Feedback submitted successfully!", "success")
            except Exception as e:
                flash("Error submitting feedback.", "error")
                
    # On GET or empty POST, show empty or all. We will just return empty list as default, or we can fetch all.
    cursor.close()
    conn.close()
    
    return render_template('fp.html', medicines=medicines)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        action = request.form.get('action')
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db_connection()
        if not conn:
            return "Database connection failed", 500
        cursor = conn.cursor()
        
        if action == 'register':
            mobile = request.form.get('mobile')
            hashed_password = generate_password_hash(password)
            try:
                cursor.execute('SELECT COUNT(*) FROM users')
                count = cursor.fetchone()[0]
                is_admin = True if count == 0 else False
                
                if DATABASE_URL:
                    cursor.execute('INSERT INTO users (username, mobile, password_hash, is_admin) VALUES (%s, %s, %s, %s)', (username, mobile, hashed_password, is_admin))
                else:
                    cursor.execute('INSERT INTO users (username, mobile, password_hash, is_admin) VALUES (?, ?, ?, ?)', (username, mobile, hashed_password, is_admin))
                conn.commit()
                flash("Registration successful! Please sign in.", "success")
            except Exception as e:
                flash("Username or Mobile already exists.", "error")
                
        elif action == 'login':
            try:
                if DATABASE_URL:
                    cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
                    user = cursor.fetchone()
                    if user:
                        cols = [desc[0] for desc in cursor.description]
                        user = dict(zip(cols, user))
                else:
                    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
                    user = cursor.fetchone()
                    if user:
                        user = dict(user)
                        
                if user and check_password_hash(user['password_hash'], password):
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    session['is_admin'] = user['is_admin']
                    flash("Logged in successfully!", "success")
                    return redirect(url_for('fp'))
                else:
                    flash("Invalid credentials.", "error")
            except Exception as e:
                flash("Login error.", "error")
                
        cursor.close()
        conn.close()
        
    return render_template('signup.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not session.get('is_admin'):
        flash("Access denied. Admin privileges required.", "error")
        return redirect(url_for('fp'))
        
    conn = get_db_connection()
    if not conn:
        return "Database connection failed", 500
    cursor = conn.cursor()
    
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add_medicine':
            formula = request.form.get('formula_name')
            brand = request.form.get('brand_title')
            cat = request.form.get('category', 'General')
            p_1mg = request.form.get('price_1mg')
            p_apollo = request.form.get('price_apollo')
            p_pharmeasy = request.form.get('price_pharmeasy')
            p_dava = request.form.get('price_davaindia')
            try:
                if DATABASE_URL:
                    cursor.execute(
                        'INSERT INTO medicines (formula_name, brand_title, category, price_1mg, price_apollo, price_pharmeasy, price_davaindia) VALUES (%s, %s, %s, %s, %s, %s, %s)',
                        (formula, brand, cat, p_1mg, p_apollo, p_pharmeasy, p_dava)
                    )
                else:
                    cursor.execute(
                        'INSERT INTO medicines (formula_name, brand_title, category, price_1mg, price_apollo, price_pharmeasy, price_davaindia) VALUES (?, ?, ?, ?, ?, ?, ?)',
                        (formula, brand, cat, p_1mg, p_apollo, p_pharmeasy, p_dava)
                    )
                conn.commit()
                flash("Medicine added to inventory successfully!", "success")
            except Exception as e:
                flash(f"Error adding medicine: {e}", "error")
                
        elif action == 'update_price':
            medicine_id = request.form.get('medicine_id')
            p_1mg = request.form.get('new_price_1mg')
            p_apollo = request.form.get('new_price_apollo')
            p_pharmeasy = request.form.get('new_price_pharmeasy')
            p_dava = request.form.get('new_price_davaindia')
            try:
                if DATABASE_URL:
                    cursor.execute(
                        'UPDATE medicines SET price_1mg=%s, price_apollo=%s, price_pharmeasy=%s, price_davaindia=%s WHERE id=%s',
                        (p_1mg, p_apollo, p_pharmeasy, p_dava, medicine_id)
                    )
                else:
                    cursor.execute(
                        'UPDATE medicines SET price_1mg=?, price_apollo=?, price_pharmeasy=?, price_davaindia=? WHERE id=?',
                        (p_1mg, p_apollo, p_pharmeasy, p_dava, medicine_id)
                    )
                conn.commit()
                flash("Cost correction applied successfully!", "success")
            except Exception as e:
                flash(f"Error updating price: {e}", "error")
                
    # Fetch Stats
    try:
        cursor.execute('SELECT COUNT(*) FROM users')
        users_count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM medicines')
        meds_count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM suggestions')
        sugg_count = cursor.fetchone()[0]
        stats = {'users': users_count, 'medicines': meds_count, 'suggestions': sugg_count}
    except Exception:
        stats = {'users': 0, 'medicines': 0, 'suggestions': 0}

    try:
        if DATABASE_URL:
            cursor.execute('SELECT * FROM medicines ORDER BY id DESC')
            cols = [desc[0] for desc in cursor.description]
            medicines = [dict(zip(cols, row)) for row in cursor.fetchall()]
        else:
            cursor.execute('SELECT * FROM medicines ORDER BY id DESC')
            medicines = [dict(row) for row in cursor.fetchall()]
    except Exception:
        medicines = []
        
    cursor.close()
    conn.close()
    
    return render_template('admin.html', medicines=medicines, stats=stats)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('fp'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
