import os
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mail import Mail, Message
from werkzeug.utils import secure_filename
from flask import render_template, request, redirect, url_for, session, flash
from flask_mail import Message

app = Flask(__name__)
app.secret_key = "srinjoy_ultra_secret_key" # Change this for production

# --- CONFIGURATION ---
# Email Config (Example for Gmail)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'bcacoding25.28@gmail.com' 
app.config['MAIL_PASSWORD'] = 'ttfv unfv fizl cjvn' # Use App Password, not regular password
mail = Mail(app)

# Upload Config
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# --- HELPER FUNCTIONS ---
def load_json(filename):
    path = f"data/{filename}.json"
    
    # 1. If file doesn't exist, return empty list
    if not os.path.exists(path):
        return []
    
    # 2. Check if file is empty (0 bytes)
    if os.path.getsize(path) == 0:
        return []

    try:
        with open(path, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        # 3. If file has gibberish/errors, return empty list instead of crashing
        return []

def save_json(filename, data):
    with open(f"data/{filename}.json", 'w') as f:
        json.dump(data, f, indent=4)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- ROUTES ---

@app.route('/')
def index():
    projects = load_json('projects')
    internships = load_json('internships')
    certs = load_json('certs')
    return render_template('index.html', projects=projects, internships=internships, certs=certs)

@app.route('/projects')
def projects():
    all_projects = load_json('projects')
    # If not logged in, slice to 5
    display_projects = all_projects if session.get('user') else all_projects[:5]
    return render_template('projects.html', projects=display_projects, total_count=len(all_projects))

@app.route('/certifications')
def certifications():
    all_certs = load_json('certs')
    display_certs = all_certs if session.get('user') else all_certs[:5]
    return render_template('certs.html', certs=display_certs, total_count=len(all_certs))

@app.route('/internships')
def internships():
    all_interns = load_json('internships')
    display_interns = all_interns if session.get('user') else all_interns[:5]
    return render_template('internships.html', internships=display_interns, total_count=len(all_interns))

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if not session.get('user'):
        flash("Please login to access the contact page.", "danger")
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Logic to handle contact form (could save to a messages.json)
        flash("Message sent successfully! Srinjoy will get back to you soon.", "success")
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Admin Check
        if email == "srinjoy@admin.com" and password == "Bca@4567":
            session['user'] = email
            session['is_admin'] = True
            return redirect(url_for('admin_dash'))

        # User Check
        users = load_json('users')
        for user in users:
            if user['email'] == email and user['password'] == password:
                session['user'] = email
                session['user_name'] = user['name']
                flash(f"Welcome back, {user['name']}!", "success")
                return redirect(url_for('index'))
        
        flash("Invalid credentials. Try again.", "danger")
    return render_template('login.html')

@app.route('/signup', methods=['POST'])
def signup():
    # 1. Collect form data
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')

    # 2. Check if user already exists in JSON
    users = load_json('users')
    if any(u['email'] == email for u in users):
        flash("Email already registered. Please login.", "danger")
        return redirect(url_for('login'))

    # 3. Save new user to JSON database
    new_user = {"name": name, "email": email, "password": password}
    users.append(new_user)
    save_json('users', users)

    # 4. Send the ENHANCED Welcome Email
    try:
        msg = Message(
            subject="Welcome to Srinjoy Biswas' Portfolio",
            sender=app.config.get('MAIL_DEFAULT_SENDER') or app.config.get('MAIL_USERNAME'),
            recipients=[email]
        )
        
        # Attach the HTML template we created
        # This looks for 'templates/welcome_email.html'
        msg.html = render_template('welcome_email.html', name=name)
        
        # Fallback plain-text version for older email clients
        msg.body = f"Hi {name}, thank you for signing up! You now have full access to my portfolio."
        
        mail.send(msg)
    except Exception as e:
        # We print the error to the console but don't crash the app for the user
        print(f"Mail Error: {e}")

    # 5. Set session and redirect
    session['user'] = email
    session['user_name'] = name
    
    flash("Account created successfully! A welcome email has been sent.", "success")
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# --- ADMIN ROUTES ---

@app.route('/admin')
def admin_dash():
    if not session.get('is_admin'):
        return redirect(url_for('login'))
    return render_template('admin_dash.html', 
                           projects=load_json('projects'),
                           internships=load_json('internships'),
                           certs=load_json('certs'))

@app.route('/admin/add_project', methods=['POST'])
def add_project():
    if not session.get('is_admin'): return redirect(url_for('login'))
    
    file = request.files['image']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], 'projects', filename))
        
        projects = load_json('projects')
        projects.append({
            "name": request.form.get('name'),
            "stack": request.form.get('stack'),
            "github": request.form.get('github'),
            "deployed": request.form.get('deployed'),
            "image": filename
        })
        save_json('projects', projects)
        flash("Project added successfully!", "success")
    return redirect(url_for('admin_dash'))
@app.route('/admin/add_intern', methods=['POST'])
def add_intern():
    if not session.get('is_admin'): return redirect(url_for('login'))
    
    file = request.files['image']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Ensure the folder exists: static/uploads/internships
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], 'internships', filename))
        
        internships = load_json('internships')
        internships.append({
            "company": request.form.get('company'),
            "year": request.form.get('year'),
            "role": request.form.get('role'),
            "image": filename
        })
        save_json('internships', internships)
        flash("Internship added successfully!", "success")
    return redirect(url_for('admin_dash'))

@app.route('/admin/add_cert', methods=['POST'])
def add_cert():
    if not session.get('is_admin'): return redirect(url_for('login'))
    
    file = request.files['image']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Ensure the folder exists: static/uploads/certs
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], 'certs', filename))
        
        certs = load_json('certs')
        certs.append({
            "domain": request.form.get('domain'),
            "platform": request.form.get('platform'),
            "year": request.form.get('year'),
            "image": filename
        })
        save_json('certs', certs)
        flash("Certification added successfully!", "success")
    return redirect(url_for('admin_dash'))


@app.route('/skills')
def skills():
    # You can move this to a skills.json later if you want it to be editable via Admin
    tech_skills = {
        "Frontend": [("HTML5/CSS3", 95), ("W3.CSS", 90), ("JavaScript", 75)],
        "Backend": [("Python", 85), ("Flask", 80), ("C++", 70)],
        "Databases": [("JSON/File-based", 90), ("MySQL", 70)],
        "Tools": [("Git/GitHub", 85), ("PC Building", 95), ("VS Code", 90)],
        "Soft Skills": [("Problem Solving", 85), ("Management", 80)]
    }
    return render_template('skills.html', categories=tech_skills)

# Similar routes would be created for /admin/add_intern and /admin/add_cert

# Create required folders (runs always)
required_folders = [
    'data',
    'static/uploads/projects',
    'static/uploads/internships',
    'static/uploads/certs'
]

for folder in required_folders:
    if not os.path.exists(folder):
        os.makedirs(folder)
        print(f"Created missing folder: {folder}")

# Run app locally only
if __name__ == '__main__':
    app.run()