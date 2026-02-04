# Quick Start Guide

Get the Flask Event Management System up and running in minutes!

## 🚀 Installation (5 minutes)

### Step 1: Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Unix/MacOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

```bash
# Copy example file
cp .env.example .env

# Generate secure keys
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))"
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(32))"

# Add the generated keys to .env file
```

Your `.env` file should look like:
```
SECRET_KEY=aA8-snDu0eL33gdZSLjlHKIVwwypRLPs9zexBGHFB6U
JWT_SECRET_KEY=Df_VhdN0wJ_CoPj2ThkIoLztPw9FNjViEEY5MptJDiE
DATABASE_URL=sqlite:///app.db
CORS_ORIGINS=http://localhost:3000,http://localhost:8080
FORCE_HTTPS=false
```

### Step 3: Create Test Users

```bash
python scripts/create_test_users.py
```

You'll see:
```
✅ Created admin        | Username: admin           | Password: Admin123!
✅ Created coordinator  | Username: coordinator     | Password: Coord123!
✅ Created volunteer    | Username: volunteer       | Password: Volun123!
✅ Created participant  | Username: participant     | Password: Parti123!
```

### Step 4: Start the Application

```bash
python run.py
```

You should see:
```
✅ Database connected successfully
✅ Database tables created successfully
📊 Database URI: sqlite://...
 * Running on http://127.0.0.1:5000
```

## ✅ Verify Installation

Run the status check:

```bash
python scripts/check_status.py
```

Expected output:
```
======================================================================
🔍 SYSTEM STATUS CHECK
======================================================================

📋 Environment Configuration:
  SECRET_KEY           : ✅ Set
  JWT_SECRET_KEY       : ✅ Set
  DATABASE_URL         : sqlite:///app.db

✅ Database connected successfully

👥 User Accounts:
  ✅ Total users: 4
  
  📊 Users by role:
     admin        : 1 user(s)
     coordinator  : 1 user(s)
     participant  : 1 user(s)
     volunteer    : 1 user(s)

🔒 Security Features:
  CSRF Protection           : ✅ Enabled
  Security Headers          : ✅ Enabled (Talisman)
  Rate Limiting             : ✅ Enabled
  Input Validation          : ✅ Enabled (Marshmallow)
  JWT Token Expiry          : ✅ 15 minutes
  Password Hashing          : ✅ Bcrypt
  File Upload Security      : ✅ Content validation
  CORS Restrictions         : ✅ Configured

======================================================================
✅ STATUS CHECK COMPLETE
======================================================================
```

## 🔐 Test Login

### Using cURL

```bash
# Login as admin
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin123!"}'

# Expected response:
{
  "message": "Login successful",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "role": "admin"
  }
}
```

### Using Python

```python
import requests

# Login
response = requests.post(
    'http://localhost:5000/api/auth/login',
    json={'username': 'admin', 'password': 'Admin123!'}
)

print(response.json())
```

## 📋 Available Test Accounts

| Role | Username | Password | Use Case |
|------|----------|----------|----------|
| Admin | `admin` | `Admin123!` | Full system access |
| Coordinator | `coordinator` | `Coord123!` | Create and manage events |
| Volunteer | `volunteer` | `Volun123!` | Help with events |
| Participant | `participant` | `Parti123!` | Register for events |

## 🛠️ Common Commands

### User Management

```bash
# Create test users
python scripts/create_test_users.py

# Interactive user creation
python scripts/setup_users.py

# Check system status
python scripts/check_status.py
```

### Application

```bash
# Start application
python run.py

# Run with debug mode
FLASK_ENV=development python run.py
```

### Database

```bash
# Initialize migrations
alembic init migrations

# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## 🔍 Troubleshooting

### Issue: "SECRET_KEY environment variable must be set"

**Solution**: Make sure you have a `.env` file with secure keys:
```bash
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))" >> .env
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(32))" >> .env
```

### Issue: "Database connection failed"

**Solution**: Check your DATABASE_URL in `.env`:
```bash
DATABASE_URL=sqlite:///app.db
```

### Issue: "No users found"

**Solution**: Create test users:
```bash
python scripts/create_test_users.py
```

### Issue: "Module not found"

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

## 📚 Next Steps

1. **Explore the API**: Check `backend/app/routes/` for available endpoints
2. **Read Security Docs**: See `SECURITY_IMPROVEMENTS.md` for security features
3. **Customize**: Modify settings in `.env` file
4. **Deploy**: Follow production deployment guidelines

## 🎯 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/profile` - Get user profile (requires auth)
- `POST /api/auth/forgot-password` - Request password reset
- `POST /api/auth/reset-password/<token>` - Reset password

### Events
- `GET /api/events/` - List all events
- `GET /api/events/<id>` - Get event details
- `POST /api/events/` - Create event (requires auth)
- `PUT /api/events/<id>` - Update event (requires auth)
- `DELETE /api/events/<id>` - Delete event (requires auth)
- `POST /api/events/<id>/register` - Register for event (requires auth)

### Media
- `POST /api/media/upload` - Upload media (requires auth)
- `GET /api/media/event/<event_id>` - Get event media
- `DELETE /api/media/<id>` - Delete media (requires auth)

### Finance
- `POST /api/finance/expense` - Add expense (requires auth)
- `POST /api/finance/income` - Add income (requires auth)
- `GET /api/finance/event/<event_id>` - Get event finances (requires auth)

### Attendance
- `POST /api/attendance/` - Mark attendance (requires auth)
- `GET /api/attendance/event/<event_id>` - Get event attendance (requires auth)

## 💡 Tips

1. **Security**: Change test passwords before production
2. **Performance**: Use PostgreSQL for production instead of SQLite
3. **Monitoring**: Check logs regularly
4. **Backups**: Set up automated database backups
5. **Updates**: Keep dependencies updated

## 📞 Need Help?

1. Run status check: `python scripts/check_status.py`
2. Check logs in console output
3. Review `SECURITY_IMPROVEMENTS.md` for detailed documentation
4. Verify `.env` file configuration

---

**Happy Coding! 🎉**
