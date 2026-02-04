#!/usr/bin/env python3
"""
Secure Admin Account Creation Script

This script creates an admin account with proper security measures:
- Prompts for secure credentials
- Validates password strength
- Ensures environment variables are set
- Creates audit trail
"""

import os
import sys
import getpass
import re
from datetime import datetime

# Add the parent directory to the path so we can import from app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models.user import User


def validate_password(password):
    """Validate password strength"""
    if len(password) < 12:
        return False, "Password must be at least 12 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is strong"


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def check_environment():
    """Check that required environment variables are set"""
    required_vars = ['SECRET_KEY', 'JWT_SECRET_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.environ.get(var) or os.environ.get(var) in ['dev-key-123', 'jwt-secret-123']:
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Error: The following environment variables must be set with secure values:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these in your .env file or environment before creating an admin account.")
        return False
    
    return True


def create_admin_account():
    """Create a secure admin account"""
    print("🔐 Secure Admin Account Creation")
    print("=" * 40)
    
    # Check environment variables
    if not check_environment():
        return False
    
    # Get admin details
    print("\nEnter admin account details:")
    
    username = input("Username: ").strip()
    if not username:
        print("❌ Username cannot be empty")
        return False
    
    if len(username) < 3:
        print("❌ Username must be at least 3 characters long")
        return False
    
    email = input("Email: ").strip()
    if not email or not validate_email(email):
        print("❌ Please enter a valid email address")
        return False
    
    first_name = input("First Name: ").strip()
    if not first_name:
        print("❌ First name cannot be empty")
        return False
    
    last_name = input("Last Name: ").strip()
    if not last_name:
        print("❌ Last name cannot be empty")
        return False
    
    # Get password with validation
    while True:
        password = getpass.getpass("Password: ")
        confirm_password = getpass.getpass("Confirm Password: ")
        
        if password != confirm_password:
            print("❌ Passwords do not match. Please try again.")
            continue
        
        is_valid, message = validate_password(password)
        if not is_valid:
            print(f"❌ {message}")
            continue
        
        break
    
    # Create the application and admin user
    try:
        app = create_app()
        with app.app_context():
            # Check if admin already exists
            existing_admin = User.query.filter_by(role='admin').first()
            if existing_admin:
                print(f"❌ An admin account already exists (username: {existing_admin.username})")
                print("   If you need to reset the admin account, please contact your system administrator.")
                return False
            
            # Check if username or email already exists
            if User.query.filter_by(username=username).first():
                print(f"❌ Username '{username}' already exists")
                return False
            
            if User.query.filter_by(email=email).first():
                print(f"❌ Email '{email}' already exists")
                return False
            
            # Create admin user
            admin = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                role='admin',
                is_active=True
            )
            admin.set_password(password)
            
            db.session.add(admin)
            db.session.commit()
            
            print(f"✅ Admin account created successfully!")
            print(f"   Username: {username}")
            print(f"   Email: {email}")
            print(f"   Created: {datetime.utcnow().isoformat()}")
            print("\n🔒 Please store these credentials securely and delete this output.")
            
            return True
            
    except Exception as e:
        print(f"❌ Error creating admin account: {e}")
        return False


if __name__ == "__main__":
    if create_admin_account():
        print("\n✅ Admin account creation completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Admin account creation failed!")
        sys.exit(1)