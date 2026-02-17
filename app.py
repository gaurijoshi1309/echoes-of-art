from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import MySQLdb
import os
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # More secure secret key
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour session timeout

# Define the upload folder and allowed file extensions
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Database Connection
db = MySQLdb.connect(host="localhost", user="root", passwd="", db="art_gallery")
cursor = db.cursor()

# Function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'artist_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Generate secure filename
def generate_filename(original_filename):
    ext = os.path.splitext(original_filename)[1]
    return secrets.token_hex(16) + ext

@app.route('/home')
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/gallery')
def gallery():
    # Get filter parameters
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    
    # Build query with filters
    query = """
        SELECT a.*, ar.name as artist_name 
        FROM Art a 
        JOIN Artists ar ON a.artist_id = ar.artist_id 
        WHERE a.is_available = TRUE
    """
    params = []
    
    if category:
        query += " AND a.category = %s"
        params.append(category)
    
    if search:
        query += " AND (a.title LIKE %s OR a.description LIKE %s OR ar.name LIKE %s)"
        search_param = f"%{search}%"
        params.extend([search_param, search_param, search_param])
    
    query += " ORDER BY a.featured DESC, a.created_at DESC"
    
    cursor.execute(query, params)
    arts = cursor.fetchall()
    
    # Get categories for filter dropdown
    cursor.execute("SELECT DISTINCT category FROM Art WHERE category IS NOT NULL")
    categories = [row[0] for row in cursor.fetchall()]
    
    return render_template('gallery.html', arts=arts, categories=categories, 
                         current_category=category, current_search=search)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        bio = request.form.get('bio', '')
        location = request.form.get('location', '')
        website = request.form.get('website', '')
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return render_template('signup.html')
        
        # Check if email already exists
        cursor.execute("SELECT email FROM Artists WHERE email = %s", (email,))
        if cursor.fetchone():
            flash('Email already registered!', 'error')
            return render_template('signup.html')
        
        # Hash password and insert user
        hashed_password = generate_password_hash(password)
        cursor.execute("""
            INSERT INTO Artists (name, email, password, bio, location, website) 
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (name, email, hashed_password, bio, location, website))
        db.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        remember_me = request.form.get('remember_me')
        
        cursor.execute("SELECT * FROM Artists WHERE email = %s", (email,))
        artist = cursor.fetchone()
        
        if artist and check_password_hash(artist[3], password):  # artist[3] is password
            session.permanent = bool(remember_me)
            session['artist_id'] = artist[0]
            session['artist_name'] = artist[1]
            session['artist_email'] = artist[2]
            
            flash(f'Welcome back, {artist[1]}!', 'success')
            
            # Redirect to next page if specified
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    artist_name = session.get('artist_name', 'Artist')
    session.clear()
    flash(f'Goodbye, {artist_name}! You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get artist's artworks with statistics
    cursor.execute("""
        SELECT a.*, COUNT(p.purchase_id) as purchase_count
        FROM Art a 
        LEFT JOIN Purchases p ON a.art_id = p.art_id
        WHERE a.artist_id = %s
        GROUP BY a.art_id
        ORDER BY a.created_at DESC
    """, (session['artist_id'],))
    arts = cursor.fetchall()
    
    # Get dashboard statistics
    cursor.execute("SELECT COUNT(*) FROM Art WHERE artist_id = %s", (session['artist_id'],))
    total_artworks = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM Purchases WHERE artist_id = %s", (session['artist_id'],))
    total_sales = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(a.price) FROM Art a JOIN Purchases p ON a.art_id = p.art_id WHERE a.artist_id = %s", (session['artist_id'],))
    total_revenue = cursor.fetchone()[0] or 0
    
    stats = {
        'total_artworks': total_artworks,
        'total_sales': total_sales,
        'total_revenue': float(total_revenue)
    }
    
    return render_template('dashboard.html', arts=arts, stats=stats)

@app.route('/upload_art', methods=['GET', 'POST'])
@login_required
def upload_art():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        price = request.form['price']
        category = request.form.get('category', '')
        medium = request.form.get('medium', '')
        dimensions = request.form.get('dimensions', '')
        year_created = request.form.get('year_created', '')
        image = request.files['image']
        
        # Validation
        if not all([title, description, price, image]):
            flash('Please fill in all required fields and select an image.', 'error')
            return render_template('upload_art.html')
        
        try:
            price = float(price)
            if price <= 0:
                raise ValueError("Price must be positive")
        except ValueError:
            flash('Please enter a valid price.', 'error')
            return render_template('upload_art.html')
        
        if image and allowed_file(image.filename):
            # Create uploads directory if it doesn't exist
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            # Generate secure filename
            filename = generate_filename(image.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image.save(filepath)

            # Save art record in the database
            cursor.execute("""
                INSERT INTO Art (artist_id, title, description, price, image_url, category, medium, dimensions, year_created) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (session['artist_id'], title, description, price, filename, category, medium, dimensions, year_created or None))
            db.commit()
            
            flash('Artwork uploaded successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Please select a valid image file (PNG, JPG, JPEG, GIF).', 'error')
    
    return render_template('upload_art.html')

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        name = request.form['name']
        bio = request.form.get('bio', '')
        location = request.form.get('location', '')
        website = request.form.get('website', '')
        phone = request.form.get('phone', '')
        
        cursor.execute("""
            UPDATE Artists 
            SET name = %s, bio = %s, location = %s, website = %s, phone = %s
            WHERE artist_id = %s
        """, (name, bio, location, website, phone, session['artist_id']))
        db.commit()
        
        # Update session data
        session['artist_name'] = name
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    cursor.execute("SELECT * FROM Artists WHERE artist_id = %s", (session['artist_id'],))
    artist = cursor.fetchone()
    return render_template('profile.html', artist=artist)

@app.route('/delete_art/<int:art_id>', methods=['POST'])
def delete_art(art_id):
    if 'artist_id' not in session:
        return redirect(url_for('login'))

    # Fetch the image URL from the database
    cursor.execute("SELECT image_url FROM art WHERE art_id=%s AND artist_id=%s", (art_id, session['artist_id']))
    art = cursor.fetchone()

    if art:
        image_filename = art[0]
        # Delete the image file from the file system
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
        if os.path.exists(image_path):
            os.remove(image_path)

        # Delete the art entry from the database
        cursor.execute("DELETE FROM Art WHERE art_id=%s AND artist_id=%s", (art_id, session['artist_id']))
        db.commit()

    return redirect(url_for('dashboard'))

# Route to the purchase page where user fills their details
@app.route('/purchase')
def purchase():
    # Get art details from the query parameters
    art_id = request.args.get('art_id')
    art_title = request.args.get('art_title')
    art_price = request.args.get('art_price')
    
    # If any required parameters are missing, redirect to the gallery page
    if not all([art_id, art_title, art_price]):
        return redirect(url_for('gallery'))

    return render_template('purchase.html', art_id=art_id, art_title=art_title, art_price=art_price)

# Handle the purchase form submission
@app.route('/purchase_info', methods=['POST'])
def purchase_info():
    # Get the buyer's information from the form
    buyer_name = request.form['buyer_name']
    buyer_address = request.form['buyer_address']
    buyer_phone = request.form['buyer_phone']
    buyer_email = request.form.get('buyer_email', '')  # Optional email field
    
    art_id = request.form['art_id']
    art_title = request.form['art_title']
    art_price = request.form['art_price']
    
    # Fetch the artist_id from the Art table based on art_id
    cursor.execute("SELECT artist_id FROM art WHERE art_id=%s", (art_id,))
    artist = cursor.fetchone()
    
    if artist:
        artist_id = artist[0]
        
        # Insert the purchase details into the Purchases table
        cursor.execute("""
            INSERT INTO Purchases (artist_id, art_id, buyer_name, buyer_address, buyer_phone, buyer_email) 
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (artist_id, art_id, buyer_name, buyer_address, buyer_phone, buyer_email))
        db.commit()

        # Optionally, you can redirect the user to a confirmation page
        return redirect(url_for('purchase_success', art_title=art_title))

    return "Error", 400  # Return error if art_id is invalid

# Confirmation page after purchase is successful
@app.route('/purchase_success')
def purchase_success():
    art_title = request.args.get('art_title')
    return render_template('purchase_success.html', art_title=art_title)

@app.route('/artist/<int:artist_id>')
def artist_profile(artist_id):
    # Get artist information
    cursor.execute("SELECT * FROM Artists WHERE artist_id = %s", (artist_id,))
    artist = cursor.fetchone()
    
    if not artist:
        flash('Artist not found.', 'error')
        return redirect(url_for('gallery'))
    
    # Get artist's artworks
    cursor.execute("""
        SELECT * FROM Art 
        WHERE artist_id = %s AND is_available = TRUE 
        ORDER BY featured DESC, created_at DESC
    """, (artist_id,))
    artworks = cursor.fetchall()
    
    return render_template('artist_profile.html', artist=artist, artworks=artworks)

@app.route('/artwork/<int:art_id>')
def artwork_detail(art_id):
    # Get artwork with artist information
    cursor.execute("""
        SELECT a.*, ar.name as artist_name, ar.bio as artist_bio, ar.location as artist_location
        FROM Art a 
        JOIN Artists ar ON a.artist_id = ar.artist_id 
        WHERE a.art_id = %s
    """, (art_id,))
    artwork = cursor.fetchone()
    
    if not artwork:
        flash('Artwork not found.', 'error')
        return redirect(url_for('gallery'))
    
    # Get related artworks from the same artist
    cursor.execute("""
        SELECT * FROM Art 
        WHERE artist_id = %s AND art_id != %s AND is_available = TRUE 
        ORDER BY RAND() LIMIT 3
    """, (artwork[1], art_id))
    related_artworks = cursor.fetchall()
    
    return render_template('artwork_detail.html', artwork=artwork, related_artworks=related_artworks)

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.rollback()
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True)
