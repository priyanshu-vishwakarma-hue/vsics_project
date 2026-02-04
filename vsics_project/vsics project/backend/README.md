# College Event Management System - Backend

This is the backend for the College Event Management System, built with Flask.

## Setup Instructions

1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Unix/MacOS: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and update with your configuration:
   ```bash
   cp .env.example .env
   ```
6. Generate secure secret keys:
   ```bash
   python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))"
   python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(32))"
   ```
   Add these to your `.env` file
7. Run the application: `python run.py`

## Quick Start - Create Test Users

After setting up the application, create test users:

```bash
python scripts/create_test_users.py
```

This creates test accounts for all roles with secure, randomly generated passwords.

⚠️ **WARNING**: These are test accounts for development only. Never use in production!

## Check System Status

To verify everything is working correctly:

```bash
python scripts/check_status.py
```

This will show:
- ✅ Database connection status
- 👥 User accounts and roles
- 📅 Events in the system
- 🔒 Security features enabled

## Environment Variables

- `DATABASE_URL`: Database connection string (default: sqlite:///app.db)
- `SECRET_KEY`: Flask secret key for session management
- `JWT_SECRET_KEY`: Secret key for JWT tokens
- `MAIL_SERVER`: SMTP server for emails
- `MAIL_PORT`: SMTP port
- `MAIL_USE_TLS`: Use TLS for email (True/False)
- `MAIL_USERNAME`: Email username
- `MAIL_PASSWORD`: Email password
- `MAIL_DEFAULT_SENDER`: Default sender email address
- `FRONTEND_URL`: Frontend application URL
- `ADMIN_EMAIL`: Admin email for notifications

## API Documentation

The API provides endpoints for:
- Authentication (login, register, password reset)
- Event management
- Attendance tracking
- Finance management
- Certificate generation
- Announcements

## Initial Setup

After setting up the application, you need to create user accounts. You have two options:

### Option 1: Interactive Setup (Recommended for Production)
Create users one by one with secure credentials:

```bash
python scripts/setup_users.py
```

Select option 1 for interactive setup and follow the prompts to create accounts for each role.

### Option 2: Quick Setup (Development/Testing Only)
Quickly create test accounts for all roles:

```bash
python scripts/setup_users.py
```

Select option 2 for quick setup. This creates:
- Admin: `admin` / `Admin123!`
- Coordinator: `coordinator` / `Coord123!`
- Volunteer: `volunteer` / `Volun123!`
- Participant: `participant` / `Parti123!`

⚠️ **WARNING**: Quick setup creates accounts with weak passwords. Only use for development/testing!

### Database Connection Status

When you start the application, you'll see:
- ✅ Database connected successfully
- ✅ Database tables created successfully
- 📊 Database URI information

If you see any errors, check your DATABASE_URL in the .env file.