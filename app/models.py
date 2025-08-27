from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager
import secrets
import string

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    balance = db.Column(db.Float, default=0.0)
    referral_code = db.Column(db.String(10), unique=True, nullable=False)
    referred_by = db.Column(db.String(10), db.ForeignKey('user.referral_code'), nullable=True)
    referral_earnings = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    deposits = db.relationship('Deposit', backref='user', lazy=True)
    withdrawals = db.relationship('Withdrawal', backref='user', lazy=True)
    plans = db.relationship('Plan', backref='user', lazy=True)
    support_tickets = db.relationship('SupportTicket', backref='user', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True)
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if not self.referral_code:
            self.referral_code = self.generate_referral_code()
    
    def generate_referral_code(self):
        """Generate a unique 8-character referral code"""
        while True:
            code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
            if not User.query.filter_by(referral_code=code).first():
                return code
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_referral_link(self):
        return f"/register?ref={self.referral_code}"
    
    def get_total_earnings(self):
        """Calculate total earnings from all active plans"""
        active_plans = Plan.query.filter_by(user_id=self.id, is_active=True).all()
        return sum(plan.total_earnings for plan in active_plans)
    
    def get_active_plans(self):
        return Plan.query.filter_by(user_id=self.id, is_active=True).all()

class Deposit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    tx_id = db.Column(db.String(255), nullable=False)
    screenshot_path = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    admin_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    processed_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    def approve(self, admin_user):
        self.status = 'approved'
        self.processed_at = datetime.utcnow()
        self.processed_by = admin_user.id
        
        # Add to user balance
        self.user.balance += self.amount
        
        # Check for referral commission
        if self.user.referred_by:
            referrer = User.query.filter_by(referral_code=self.user.referred_by).first()
            if referrer and not self.user.referral_commission_paid:
                commission = self.amount * 0.05  # 5% commission
                referrer.balance += commission
                referrer.referral_earnings += commission
                self.user.referral_commission_paid = True

class Withdrawal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    wallet_address = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected, completed
    admin_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    processed_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    def approve(self, admin_user):
        if self.user.balance >= self.amount:
            self.status = 'approved'
            self.processed_at = datetime.utcnow()
            self.processed_by = admin_user.id
            self.user.balance -= self.amount
            return True
        return False

class Plan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plan_type = db.Column(db.String(20), nullable=False)  # basic, advanced, premium
    amount = db.Column(db.Float, nullable=False)
    daily_profit_rate = db.Column(db.Float, nullable=False)
    total_earnings = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    activated_at = db.Column(db.DateTime, nullable=True)
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def activate(self):
        self.is_active = True
        self.activated_at = datetime.utcnow()
        self.expires_at = self.activated_at + timedelta(days=30)
    
    def is_expired(self):
        return self.expires_at and datetime.utcnow() > self.expires_at
    
    def calculate_daily_profit(self):
        """Calculate daily profit based on plan type and amount"""
        return self.amount * self.daily_profit_rate
    
    def add_daily_profit(self):
        """Add daily profit to total earnings"""
        daily_profit = self.calculate_daily_profit()
        self.total_earnings += daily_profit
        self.user.balance += daily_profit

class ProfitLedger(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    run_date = db.Column(db.Date, nullable=False, unique=True)
    total_profit_distributed = db.Column(db.Float, default=0.0)
    active_plans_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    @classmethod
    def can_run_daily_profit(cls):
        """Check if daily profit can be run today"""
        today = datetime.utcnow().date()
        return not cls.query.filter_by(run_date=today).first()

class SupportTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='open')  # open, in_progress, closed
    priority = db.Column(db.String(20), default='medium')  # low, medium, high
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    replies = db.relationship('TicketReply', backref='ticket', lazy=True, order_by='TicketReply.created_at')

class TicketReply(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('support_ticket.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_admin_reply = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(20), default='info')  # info, success, warning, error
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @classmethod
    def create_notification(cls, user_id, title, message, type='info'):
        notification = cls(
            user_id=user_id,
            title=title,
            message=message,
            type=type
        )
        db.session.add(notification)
        db.session.commit()
        return notification
