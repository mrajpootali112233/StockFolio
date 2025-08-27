from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, TextAreaField, SelectField, SubmitField, FileField
from wtforms.validators import DataRequired, NumberRange, Length
from app.models import User, Deposit, Withdrawal, Plan, SupportTicket, Notification
from app import db
from config import Config
import os
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta

user_bp = Blueprint('user', __name__)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

class DepositForm(FlaskForm):
    amount = FloatField('Amount ($)', validators=[DataRequired(), NumberRange(min=1)])
    tx_id = StringField('Transaction ID', validators=[DataRequired(), Length(min=10)])
    screenshot = FileField('Screenshot/Proof')
    submit = SubmitField('Submit Deposit')

class WithdrawalForm(FlaskForm):
    amount = FloatField('Amount ($)', validators=[DataRequired(), NumberRange(min=Config.MIN_WITHDRAWAL)])
    wallet_address = StringField('Wallet Address', validators=[DataRequired(), Length(min=10)])
    submit = SubmitField('Request Withdrawal')

class PlanForm(FlaskForm):
    plan_type = SelectField('Plan Type', choices=[
        ('basic', 'Basic Plan ($1-$50) - 6% daily'),
        ('advanced', 'Advanced Plan ($51-$100) - 8% daily'),
        ('premium', 'Premium Plan ($101-$5000) - 10% daily')
    ], validators=[DataRequired()])
    amount = FloatField('Amount ($)', validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Activate Plan')

class SupportTicketForm(FlaskForm):
    subject = StringField('Subject', validators=[DataRequired(), Length(min=5, max=100)])
    message = TextAreaField('Message', validators=[DataRequired(), Length(min=10)])
    priority = SelectField('Priority', choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High')
    ], validators=[DataRequired()])
    submit = SubmitField('Submit Ticket')

@user_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    # Get user statistics
    total_deposits = sum(deposit.amount for deposit in current_user.deposits if deposit.status == 'approved')
    total_withdrawals = sum(withdrawal.amount for withdrawal in current_user.withdrawals if withdrawal.status in ['approved', 'completed'])
    active_plans = current_user.get_active_plans()
    total_earnings = current_user.get_total_earnings()
    
    # Get recent activities
    recent_deposits = Deposit.query.filter_by(user_id=current_user.id).order_by(Deposit.created_at.desc()).limit(5).all()
    recent_withdrawals = Withdrawal.query.filter_by(user_id=current_user.id).order_by(Withdrawal.created_at.desc()).limit(5).all()
    recent_notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).order_by(Notification.created_at.desc()).limit(5).all()
    
    return render_template('user/dashboard.html',
                         total_deposits=total_deposits,
                         total_withdrawals=total_withdrawals,
                         active_plans=active_plans,
                         total_earnings=total_earnings,
                         recent_deposits=recent_deposits,
                         recent_withdrawals=recent_withdrawals,
                         recent_notifications=recent_notifications)

@user_bp.route('/deposits', methods=['GET', 'POST'])
@login_required
def deposits():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    form = DepositForm()
    if form.validate_on_submit():
        # Handle file upload
        screenshot_path = None
        if form.screenshot.data:
            file = form.screenshot.data
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{current_user.id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
                file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
                file.save(file_path)
                screenshot_path = f"uploads/{filename}"
        
        deposit = Deposit(
            user_id=current_user.id,
            amount=form.amount.data,
            tx_id=form.tx_id.data,
            screenshot_path=screenshot_path
        )
        
        db.session.add(deposit)
        db.session.commit()
        
        flash('Deposit submitted successfully! It will be reviewed by admin.', 'success')
        return redirect(url_for('user.deposits'))
    
    deposits_list = Deposit.query.filter_by(user_id=current_user.id).order_by(Deposit.created_at.desc()).all()
    return render_template('user/deposits.html', form=form, deposits=deposits_list)

@user_bp.route('/withdrawals', methods=['GET', 'POST'])
@login_required
def withdrawals():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    form = WithdrawalForm()
    if form.validate_on_submit():
        if form.amount.data > current_user.balance:
            flash('Insufficient balance for withdrawal.', 'error')
        else:
            withdrawal = Withdrawal(
                user_id=current_user.id,
                amount=form.amount.data,
                wallet_address=form.wallet_address.data
            )
            
            db.session.add(withdrawal)
            db.session.commit()
            
            flash('Withdrawal request submitted successfully!', 'success')
            return redirect(url_for('user.withdrawals'))
    
    withdrawals_list = Withdrawal.query.filter_by(user_id=current_user.id).order_by(Withdrawal.created_at.desc()).all()
    return render_template('user/withdrawals.html', form=form, withdrawals=withdrawals_list)

@user_bp.route('/plans', methods=['GET', 'POST'])
@login_required
def plans():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    form = PlanForm()
    if form.validate_on_submit():
        plan_type = form.plan_type.data
        amount = form.amount.data
        
        # Validate plan limits
        limits = Config.PLAN_LIMITS[plan_type]
        if amount < limits['min'] or amount > limits['max']:
            flash(f'Amount must be between ${limits["min"]} and ${limits["max"]} for {plan_type.title()} plan.', 'error')
        elif amount > current_user.balance:
            flash('Insufficient balance to activate this plan.', 'error')
        else:
            # Create plan
            plan = Plan(
                user_id=current_user.id,
                plan_type=plan_type,
                amount=amount,
                daily_profit_rate=Config.PROFIT_RATES[plan_type]
            )
            
            # Deduct from balance and activate plan
            current_user.balance -= amount
            plan.activate()
            
            db.session.add(plan)
            db.session.commit()
            
            flash(f'{plan_type.title()} plan activated successfully!', 'success')
            return redirect(url_for('user.plans'))
    
    plans_list = Plan.query.filter_by(user_id=current_user.id).order_by(Plan.created_at.desc()).all()
    return render_template('user/plans.html', form=form, plans=plans_list)

@user_bp.route('/referrals')
@login_required
def referrals():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    # Get referred users
    referred_users = User.query.filter_by(referred_by=current_user.referral_code).all()
    
    return render_template('user/referrals.html', 
                         referred_users=referred_users,
                         referral_link=request.host_url.rstrip('/') + current_user.get_referral_link())

@user_bp.route('/earnings')
@login_required
def earnings():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    active_plans = current_user.get_active_plans()
    total_earnings = current_user.get_total_earnings()
    
    # Prepare chart data
    chart_data = {
        'labels': [],
        'earnings': [],
        'plans': []
    }
    
    for plan in active_plans:
        chart_data['labels'].append(f'Plan {plan.id}')
        chart_data['earnings'].append(plan.total_earnings)
        chart_data['plans'].append(plan.plan_type.title())
    
    return render_template('user/earnings.html', 
                         active_plans=active_plans,
                         total_earnings=total_earnings,
                         chart_data=chart_data)

@user_bp.route('/support', methods=['GET', 'POST'])
@login_required
def support():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    form = SupportTicketForm()
    if form.validate_on_submit():
        ticket = SupportTicket(
            user_id=current_user.id,
            subject=form.subject.data,
            message=form.message.data,
            priority=form.priority.data
        )
        
        db.session.add(ticket)
        db.session.commit()
        
        flash('Support ticket submitted successfully!', 'success')
        return redirect(url_for('user.support'))
    
    tickets = SupportTicket.query.filter_by(user_id=current_user.id).order_by(SupportTicket.created_at.desc()).all()
    return render_template('user/support.html', form=form, tickets=tickets)

@user_bp.route('/support/<int:ticket_id>')
@login_required
def view_ticket(ticket_id):
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    ticket = SupportTicket.query.filter_by(id=ticket_id, user_id=current_user.id).first_or_404()
    return render_template('user/view_ticket.html', ticket=ticket)

@user_bp.route('/notifications')
@login_required
def notifications():
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    notifications_list = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    return render_template('user/notifications.html', notifications=notifications_list)

@user_bp.route('/notifications/mark-read/<int:notification_id>')
@login_required
def mark_notification_read(notification_id):
    if current_user.is_admin:
        return redirect(url_for('admin.dashboard'))
    
    notification = Notification.query.filter_by(id=notification_id, user_id=current_user.id).first_or_404()
    notification.is_read = True
    db.session.commit()
    
    return jsonify({'success': True})
