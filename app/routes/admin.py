from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length
from app.models import User, Deposit, Withdrawal, Plan, ProfitLedger, SupportTicket, TicketReply, Notification
from app import db
from config import Config
from datetime import datetime, timedelta
from functools import wraps

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

class UserEditForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired()])
    balance = FloatField('Balance', validators=[NumberRange(min=0)])
    is_active = SelectField('Status', choices=[('1', 'Active'), ('0', 'Inactive')])
    submit = SubmitField('Update User')

class ManualProfitForm(FlaskForm):
    user_id = SelectField('User', coerce=int, validators=[DataRequired()])
    amount = FloatField('Amount', validators=[DataRequired(), NumberRange(min=0.01)])
    notes = TextAreaField('Notes')
    submit = SubmitField('Credit User')

class TicketReplyForm(FlaskForm):
    message = TextAreaField('Reply', validators=[DataRequired(), Length(min=1)])
    submit = SubmitField('Send Reply')

@admin_bp.route('/admin')
@login_required
@admin_required
def dashboard():
    # Get statistics
    total_users = User.query.filter_by(is_admin=False).count()
    active_users = User.query.filter_by(is_admin=False, is_active=True).count()
    pending_deposits = Deposit.query.filter_by(status='pending').count()
    pending_withdrawals = Withdrawal.query.filter_by(status='pending').count()
    active_plans = Plan.query.filter_by(is_active=True).count()
    open_tickets = SupportTicket.query.filter_by(status='open').count()
    
    # Get recent activities
    recent_deposits = Deposit.query.order_by(Deposit.created_at.desc()).limit(10).all()
    recent_withdrawals = Withdrawal.query.order_by(Withdrawal.created_at.desc()).limit(10).all()
    recent_users = User.query.filter_by(is_admin=False).order_by(User.created_at.desc()).limit(10).all()
    
    # Check if daily profit can be run
    can_run_profit = ProfitLedger.can_run_daily_profit()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         active_users=active_users,
                         pending_deposits=pending_deposits,
                         pending_withdrawals=pending_withdrawals,
                         active_plans=active_plans,
                         open_tickets=open_tickets,
                         recent_deposits=recent_deposits,
                         recent_withdrawals=recent_withdrawals,
                         recent_users=recent_users,
                         can_run_profit=can_run_profit)

@admin_bp.route('/admin/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = User.query.filter_by(is_admin=False)
    if search:
        query = query.filter(
            (User.username.contains(search)) |
            (User.email.contains(search))
        )
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/users.html', users=users, search=search)

@admin_bp.route('/admin/users/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash('Cannot edit admin user.', 'error')
        return redirect(url_for('admin.users'))
    
    form = UserEditForm(obj=user)
    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.balance = form.balance.data
        user.is_active = bool(int(form.is_active.data))
        
        db.session.commit()
        flash('User updated successfully.', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/edit_user.html', form=form, user=user)

@admin_bp.route('/admin/users/<int:user_id>/toggle')
@login_required
@admin_required
def toggle_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash('Cannot modify admin user.', 'error')
        return redirect(url_for('admin.users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'User {user.username} has been {status}.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/admin/deposits')
@login_required
@admin_required
def deposits():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Deposit.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    deposits = query.order_by(Deposit.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/deposits.html', deposits=deposits, status_filter=status_filter)

@admin_bp.route('/admin/deposits/<int:deposit_id>/approve')
@login_required
@admin_required
def approve_deposit(deposit_id):
    deposit = Deposit.query.get_or_404(deposit_id)
    
    if deposit.status != 'pending':
        flash('Deposit has already been processed.', 'error')
        return redirect(url_for('admin.deposits'))
    
    deposit.approve(current_user)
    db.session.commit()
    
    # Create notification for user
    Notification.create_notification(
        deposit.user_id,
        'Deposit Approved',
        f'Your deposit of ${deposit.amount} has been approved.',
        'success'
    )
    
    flash('Deposit approved successfully.', 'success')
    return redirect(url_for('admin.deposits'))

@admin_bp.route('/admin/deposits/<int:deposit_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_deposit(deposit_id):
    deposit = Deposit.query.get_or_404(deposit_id)
    notes = request.form.get('notes', '')
    
    if deposit.status != 'pending':
        flash('Deposit has already been processed.', 'error')
        return redirect(url_for('admin.deposits'))
    
    deposit.status = 'rejected'
    deposit.admin_notes = notes
    deposit.processed_at = datetime.utcnow()
    deposit.processed_by = current_user.id
    
    db.session.commit()
    
    # Create notification for user
    Notification.create_notification(
        deposit.user_id,
        'Deposit Rejected',
        f'Your deposit of ${deposit.amount} has been rejected. Reason: {notes}',
        'error'
    )
    
    flash('Deposit rejected successfully.', 'success')
    return redirect(url_for('admin.deposits'))

@admin_bp.route('/admin/withdrawals')
@login_required
@admin_required
def withdrawals():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Withdrawal.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    withdrawals = query.order_by(Withdrawal.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/withdrawals.html', withdrawals=withdrawals, status_filter=status_filter)

@admin_bp.route('/admin/withdrawals/<int:withdrawal_id>/approve')
@login_required
@admin_required
def approve_withdrawal(withdrawal_id):
    withdrawal = Withdrawal.query.get_or_404(withdrawal_id)
    
    if withdrawal.status != 'pending':
        flash('Withdrawal has already been processed.', 'error')
        return redirect(url_for('admin.withdrawals'))
    
    if withdrawal.approve(current_user):
        db.session.commit()
        
        # Create notification for user
        Notification.create_notification(
            withdrawal.user_id,
            'Withdrawal Approved',
            f'Your withdrawal of ${withdrawal.amount} has been approved.',
            'success'
        )
        
        flash('Withdrawal approved successfully.', 'success')
    else:
        flash('Insufficient balance for withdrawal.', 'error')
    
    return redirect(url_for('admin.withdrawals'))

@admin_bp.route('/admin/withdrawals/<int:withdrawal_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_withdrawal(withdrawal_id):
    withdrawal = Withdrawal.query.get_or_404(withdrawal_id)
    notes = request.form.get('notes', '')
    
    if withdrawal.status != 'pending':
        flash('Withdrawal has already been processed.', 'error')
        return redirect(url_for('admin.withdrawals'))
    
    withdrawal.status = 'rejected'
    withdrawal.admin_notes = notes
    withdrawal.processed_at = datetime.utcnow()
    withdrawal.processed_by = current_user.id
    
    db.session.commit()
    
    # Create notification for user
    Notification.create_notification(
        withdrawal.user_id,
        'Withdrawal Rejected',
        f'Your withdrawal of ${withdrawal.amount} has been rejected. Reason: {notes}',
        'error'
    )
    
    flash('Withdrawal rejected successfully.', 'success')
    return redirect(url_for('admin.withdrawals'))

@admin_bp.route('/admin/plans')
@login_required
@admin_required
def plans():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Plan.query
    if status_filter == 'active':
        query = query.filter_by(is_active=True)
    elif status_filter == 'expired':
        query = query.filter(Plan.expires_at < datetime.utcnow())
    
    plans = query.order_by(Plan.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/plans.html', plans=plans, status_filter=status_filter)

@admin_bp.route('/admin/profit/run-daily')
@login_required
@admin_required
def run_daily_profit():
    if not ProfitLedger.can_run_daily_profit():
        flash('Daily profit has already been run today.', 'error')
        return redirect(url_for('admin.dashboard'))
    
    active_plans = Plan.query.filter_by(is_active=True).all()
    total_profit = 0
    
    for plan in active_plans:
        if not plan.is_expired():
            daily_profit = plan.calculate_daily_profit()
            plan.add_daily_profit()
            total_profit += daily_profit
    
    # Create profit ledger entry
    ledger = ProfitLedger(
        run_date=datetime.utcnow().date(),
        total_profit_distributed=total_profit,
        active_plans_count=len(active_plans),
        created_by=current_user.id
    )
    
    db.session.add(ledger)
    db.session.commit()
    
    flash(f'Daily profit distributed: ${total_profit:.2f} to {len(active_plans)} active plans.', 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/admin/profit/manual', methods=['GET', 'POST'])
@login_required
@admin_required
def manual_profit():
    form = ManualProfitForm()
    form.user_id.choices = [(user.id, f'{user.username} ({user.email})') 
                           for user in User.query.filter_by(is_admin=False).all()]
    
    if form.validate_on_submit():
        user = User.query.get(form.user_id.data)
        if user:
            user.balance += form.amount.data
            db.session.commit()
            
            # Create notification
            Notification.create_notification(
                user.id,
                'Manual Credit',
                f'You have been credited ${form.amount.data}. Notes: {form.notes.data}',
                'success'
            )
            
            flash(f'${form.amount.data} credited to {user.username}.', 'success')
            return redirect(url_for('admin.dashboard'))
    
    return render_template('admin/manual_profit.html', form=form)

@admin_bp.route('/admin/support')
@login_required
@admin_required
def support():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = SupportTicket.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    tickets = query.order_by(SupportTicket.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/support.html', tickets=tickets, status_filter=status_filter)

@admin_bp.route('/admin/support/<int:ticket_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def view_ticket(ticket_id):
    ticket = SupportTicket.query.get_or_404(ticket_id)
    form = TicketReplyForm()
    
    if form.validate_on_submit():
        reply = TicketReply(
            ticket_id=ticket.id,
            user_id=current_user.id,
            message=form.message.data,
            is_admin_reply=True
        )
        
        # Update ticket status
        if ticket.status == 'open':
            ticket.status = 'in_progress'
        
        db.session.add(reply)
        db.session.commit()
        
        # Create notification for user
        Notification.create_notification(
            ticket.user_id,
            'Support Ticket Reply',
            f'Admin has replied to your ticket: {ticket.subject}',
            'info'
        )
        
        flash('Reply sent successfully.', 'success')
        return redirect(url_for('admin.view_ticket', ticket_id=ticket.id))
    
    return render_template('admin/view_ticket.html', ticket=ticket, form=form)

@admin_bp.route('/admin/support/<int:ticket_id>/status/<status>')
@login_required
@admin_required
def update_ticket_status(ticket_id, status):
    ticket = SupportTicket.query.get_or_404(ticket_id)
    
    if status in ['open', 'in_progress', 'closed']:
        ticket.status = status
        db.session.commit()
        flash(f'Ticket status updated to {status}.', 'success')
    
    return redirect(url_for('admin.view_ticket', ticket_id=ticket.id))

@admin_bp.route('/admin/logs')
@login_required
@admin_required
def logs():
    page = request.args.get('page', 1, type=int)
    
    # Get recent profit ledger entries
    profit_logs = ProfitLedger.query.order_by(ProfitLedger.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/logs.html', profit_logs=profit_logs)
