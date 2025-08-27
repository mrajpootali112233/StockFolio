# MyGrowVest - Investment Platform

A complete, production-ready Flask investment platform with user management, deposit/withdrawal processing, investment plans, and admin controls.

## 🚀 Features

### User Features
- **Dashboard**: Overview of balance, deposits, withdrawals, and active plans
- **Deposits**: Binance-only deposits with TX ID and screenshot upload
- **Withdrawals**: Minimum $20 withdrawal requests
- **Investment Plans**: 30-day locked plans with daily profit rates
- **Referrals**: Unique referral links with one-time commission
- **Earnings**: Profit tracking with Chart.js visualization
- **Support**: Ticket system with admin replies
- **Notifications**: Real-time updates for all activities

### Admin Features
- **User Management**: View, edit, suspend, and delete users
- **Deposit Management**: Approve/reject deposits with proof
- **Withdrawal Management**: Process withdrawal requests
- **Plan Management**: Monitor active and expired plans
- **Profit Distribution**: Daily profit runs and manual credits
- **Support System**: Reply to user tickets
- **Activity Logs**: Track all admin actions

## 🛠️ Tech Stack

- **Backend**: Flask (App Factory + Blueprints)
- **Database**: PostgreSQL (with SQLite fallback)
- **ORM**: SQLAlchemy with Flask-Migrate
- **Authentication**: Flask-Login with bcrypt
- **Forms**: Flask-WTF with CSRF protection
- **Frontend**: Bootstrap 5 + Chart.js
- **File Uploads**: Secure file handling with validation

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL (recommended) or SQLite
- pip (Python package manager)

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd MyGrowVest
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
cp env.example .env
```

Edit `.env` file with your configuration:
```env
# Flask Configuration
SECRET_KEY=your-super-secret-key-change-this-in-production
FLASK_ENV=development
FLASK_DEBUG=True

# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/mygrowvest
# Or for SQLite: DATABASE_URL=sqlite:///mygrowvest.db

# Admin Configuration
ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@mygrowvest.com
ADMIN_PASSWORD=admin123
```

### 5. Database Setup

#### Option A: PostgreSQL (Recommended)
1. Install PostgreSQL
2. Create database:
```sql
CREATE DATABASE mygrowvest;
```
3. Update DATABASE_URL in `.env`

#### Option B: SQLite (Development)
- No additional setup required, will create `mygrowvest.db` automatically

### 6. Initialize Database
```bash
flask init-db
flask create-admin
```

### 7. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 🔐 Default Admin Credentials

**Username**: `admin`  
**Password**: `admin123`  
**Email**: `admin@mygrowvest.com`

⚠️ **IMPORTANT**: Change these credentials immediately after first login!

## 🛠️ CLI Commands

### Database Management
```bash
# Initialize database tables
flask init-db

# Create default admin user
flask create-admin

# Reset admin password
flask reset-admin-password <username> <new_password>
```

### User Management
```bash
# List all users
flask list-users

# Deactivate user
flask deactivate-user <username>

# Activate user
flask activate-user <username>
```

## 📊 Business Rules

### Investment Plans
- **Basic Plan**: $1-$50 → 6% daily profit
- **Advanced Plan**: $51-$100 → 8% daily profit  
- **Premium Plan**: $101-$5000 → 10% daily profit
- **Lock Period**: 30 days (no refund of principal)
- **Profit Distribution**: Admin-controlled daily runs

### Deposits
- **Payment Method**: Binance only (ID: 941704599)
- **Required**: TX ID + screenshot proof
- **Processing**: Manual admin approval/rejection

### Withdrawals
- **Minimum**: $20 (enforced server-side)
- **Processing**: Manual admin approval
- **Balance Check**: Automatic validation

### Referrals
- **Commission**: 5% of first approved deposit
- **Type**: One-time only
- **Tracking**: Unique referral codes per user

## 🗄️ Database Schema

### Core Tables
- `user`: User accounts and authentication
- `deposit`: Deposit requests and approvals
- `withdrawal`: Withdrawal requests and processing
- `plan`: Investment plans and earnings
- `profit_ledger`: Daily profit distribution logs
- `support_ticket`: User support tickets
- `ticket_reply`: Support ticket responses
- `notification`: User notifications

## 🔧 Configuration

### Environment Variables
- `SECRET_KEY`: Flask secret key
- `DATABASE_URL`: Database connection string
- `UPLOAD_FOLDER`: File upload directory
- `MAX_CONTENT_LENGTH`: Maximum file upload size
- `BINANCE_ID`: Binance deposit ID (941704599)

### Business Rules (config.py)
- `MIN_WITHDRAWAL`: Minimum withdrawal amount ($20)
- `PLAN_LOCK_DAYS`: Plan lock period (30 days)
- `PROFIT_RATES`: Daily profit rates by plan type
- `PLAN_LIMITS`: Investment limits by plan type
- `REFERRAL_COMMISSION`: Referral commission rate (5%)

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production (Gunicorn)
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:app"]
```

## 📱 API Endpoints

### Authentication
- `GET/POST /login` - User login
- `GET/POST /register` - User registration
- `GET /logout` - User logout

### User Dashboard
- `GET /dashboard` - User dashboard
- `GET/POST /deposits` - Deposit management
- `GET/POST /withdrawals` - Withdrawal requests
- `GET/POST /plans` - Investment plans
- `GET /earnings` - Earnings overview
- `GET /referrals` - Referral system
- `GET/POST /support` - Support tickets
- `GET /notifications` - User notifications

### Admin Panel
- `GET /admin` - Admin dashboard
- `GET /admin/users` - User management
- `GET /admin/deposits` - Deposit approval
- `GET /admin/withdrawals` - Withdrawal processing
- `GET /admin/plans` - Plan monitoring
- `GET /admin/support` - Support management
- `GET /admin/logs` - Activity logs

## 🔒 Security Features

- **Password Hashing**: bcrypt with salt
- **CSRF Protection**: Flask-WTF integration
- **Input Validation**: Server-side validation
- **File Upload Security**: Type and size validation
- **Role-Based Access**: Admin/user separation
- **Session Management**: Secure session handling

## 📈 Monitoring & Logs

### Admin Logs
- Deposit approvals/rejections
- Withdrawal processing
- Daily profit distributions
- User management actions
- Support ticket responses

### User Activity
- Login/logout events
- Deposit submissions
- Withdrawal requests
- Plan activations
- Support ticket creation

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check DATABASE_URL in `.env`
   - Ensure PostgreSQL is running
   - Verify database exists

2. **Admin Login Issues**
   - Run `flask create-admin` to create admin user
   - Use default credentials: admin/admin123

3. **File Upload Errors**
   - Check UPLOAD_FOLDER permissions
   - Verify file size limits
   - Ensure allowed file types

4. **Migration Issues**
   - Run `flask db upgrade` to apply migrations
   - Check for conflicting migrations

### Support
For issues and questions:
1. Check the logs in the admin panel
2. Review the error messages
3. Verify configuration settings
4. Check database connectivity

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For technical support or questions:
- Create an issue in the repository
- Check the documentation
- Review the admin logs

---

**MyGrowVest** - Professional Investment Platform
#   S t o c k F o l i o  
 