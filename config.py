import os

class Config:
    # --- FLASK CORE ---
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'srinjoy_ultra_premium_secret_key_2026'
    
    # --- MAIL SERVER SETTINGS ---
    # To use Gmail, ensure "Less Secure Apps" is on or use an "App Password"
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = os.environ.get('EMAIL_USER') or 'your-email@gmail.com'
    MAIL_PASSWORD = os.environ.get('EMAIL_PASS') or 'your-app-password'
    MAIL_DEFAULT_SENDER = ('Srinjoy Biswas Portfolio', MAIL_USERNAME)

    # --- UPLOAD SETTINGS ---
    # Maximum size for uploaded files (16 Megabytes)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024 
    UPLOAD_FOLDER = os.path.join('static', 'uploads')
    
    # --- APP CONSTANTS ---
    ADMIN_EMAIL = "srinjoy@admin.com"
    ADMIN_PASS = "Bca@4567"