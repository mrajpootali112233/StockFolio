import click
from flask.cli import with_appcontext
from app import db
from app.models import User
from datetime import datetime

def register_commands(app):
    @app.cli.command('init-db')
    @with_appcontext
    def init_db():
        """Initialize the database."""
        db.create_all()
        click.echo('Database initialized.')
    
    @app.cli.command('create-admin')
    @with_appcontext
    def create_admin():
        """Create default admin user."""
        # Check if admin already exists
        admin = User.query.filter_by(is_admin=True).first()
        if admin:
            click.echo('Admin user already exists.')
            return
        
        # Create default admin
        admin = User(
            username='admin',
            email='admin@mygrowvest.com',
            is_admin=True
        )
        admin.set_password('admin123')
        
        db.session.add(admin)
        db.session.commit()
        
        click.echo('Default admin user created:')
        click.echo('Username: admin')
        click.echo('Password: admin123')
        click.echo('Email: admin@mygrowvest.com')
        click.echo('IMPORTANT: Change these credentials immediately!')
    
    @app.cli.command('reset-admin-password')
    @click.argument('username')
    @click.argument('new_password')
    @with_appcontext
    def reset_admin_password(username, new_password):
        """Reset admin password."""
        user = User.query.filter_by(username=username, is_admin=True).first()
        if not user:
            click.echo(f'Admin user "{username}" not found.')
            return
        
        user.set_password(new_password)
        db.session.commit()
        click.echo(f'Password for admin "{username}" has been reset successfully.')
    
    @app.cli.command('list-users')
    @with_appcontext
    def list_users():
        """List all users."""
        users = User.query.all()
        if not users:
            click.echo('No users found.')
            return
        
        click.echo('Users:')
        for user in users:
            status = 'Admin' if user.is_admin else 'User'
            active = 'Active' if user.is_active else 'Inactive'
            click.echo(f'{user.id}: {user.username} ({user.email}) - {status} - {active}')
    
    @app.cli.command('deactivate-user')
    @click.argument('username')
    @with_appcontext
    def deactivate_user(username):
        """Deactivate a user account."""
        user = User.query.filter_by(username=username).first()
        if not user:
            click.echo(f'User "{username}" not found.')
            return
        
        if user.is_admin:
            click.echo('Cannot deactivate admin user.')
            return
        
        user.is_active = False
        db.session.commit()
        click.echo(f'User "{username}" has been deactivated.')
    
    @app.cli.command('activate-user')
    @click.argument('username')
    @with_appcontext
    def activate_user(username):
        """Activate a user account."""
        user = User.query.filter_by(username=username).first()
        if not user:
            click.echo(f'User "{username}" not found.')
            return
        
        user.is_active = True
        db.session.commit()
        click.echo(f'User "{username}" has been activated.')
