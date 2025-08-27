import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///mygrowvest.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}
    
    # Binance deposit settings
    BINANCE_ID = '941704599'
    
    # Business rules
    MIN_WITHDRAWAL = 20.0
    PLAN_LOCK_DAYS = 30
    
    # Profit rates (daily)
    PROFIT_RATES = {
        'basic': 0.06,      # 6% daily for $1-$50
        'advanced': 0.08,   # 8% daily for $51-$100
        'premium': 0.10     # 10% daily for $101-$5000
    }
    
    # Plan limits
    PLAN_LIMITS = {
        'basic': {'min': 1, 'max': 50},
        'advanced': {'min': 51, 'max': 100},
        'premium': {'min': 101, 'max': 5000}
    }
    
    # Referral commission (one-time)
    REFERRAL_COMMISSION = 0.05  # 5% of first approved deposit
