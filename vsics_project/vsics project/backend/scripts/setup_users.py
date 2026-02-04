#!/usr/bin/env python3
"""
User Setup Script - Create Admin and Test Users

This script helps you set up initial users for the system:
- Create an admin account with secure credentials
- Create test user accounts for different roles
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
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    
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
        print("\nPlease set these in your .env file or environment before creating users.")
        return False
    
    return True


def create_user_interactive(role='participant'):
    """Create a user interactively"""
    print(f"\n{'='*50}")
    print(f"Creating {role.upper()} account")
    print('='*50)
    
    username = input("Username: ").strip()
    if not username or len(username) < 3:
        print("❌ Username must be at least 3 characters long")
        return None
    
    email = input("Email: ").strip()
    if not email or not validate_email(email):
        print("❌ Please enter a valid email address")
        return None
    
    first_name = input("First Name: ").strip()
    if not first_name:
        print("❌ First name cannot be empty")
        return None
    
    last_name = input("Last Name: ").strip()
    if not last_name:
        print("❌ Last name cannot be empty")
        return None
    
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
    
    return {
        'username': username,
        'email': email,
        'first_name': first_name,
        'last_name': last_name,
        'password': password,
        'role': role
    }


def create_user_from_data(app, user_data):
    """Create a user from provided data"""
    with app.app_context():
        # Check if username or email already exists
        if User.query.filter_by(username=user_data['username']).first():
            print(f"❌ Username '{user_data['username']}' already exists")
            return False
        
        if User.query.filter_by(email=user_data['email']).first():
            print(f"❌ Email '{user_data['email']}' already exists")
            return False
        
        # Create user
        user = User(
            username=user_data['username'],
            email=user_data['email'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            role=user_data['role'],
            is_active=True
        )
        user.set_password(user_data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        print(f"✅ {user_data['role'].capitalize()} account created successfully!")
        print(f"   Username: {user_data['username']}")
        print(f"   Email: {user_data['email']}")
        print(f"   Role: {user_data['role']}")
        
        return True


def setup_users():
    """Main setup function"""
    print("🔐 User Setup Script")
    print("=" * 50)
    
    # Check environment variables
    if not check_environment():
        return False
    
    # Create the application
    try:
        app = create_app()
        print("\n✅ Application initialized successfully")
    except Exception as e:
        print(f"\n❌ Error initializing application: {e}")
        return False
    
    # Check database connection
    with app.app_context():
        try:
            db.engine.connect()
            print("✅ Database connected successfully")
        except Exception as e:
            print(f"❌ Database connection error: {e}")
            return False
    
    print("\n" + "="*50)
    print("What would you like to do?")
    print("="*50)
    print("1. Create Admin account")
    print("2. Create Coordinator account")
    print("3. Create Volunteer account")
    print("4. Create Participant account")
    print("5. Create all test accounts (one of each role)")
    print("6. Exit")
    
    choice = input("\nEnter your choice (1-6): ").strip()
    
    if choice == '1':
        user_data = create_user_interactive('admin')
        if user_data:
            return create_user_from_data(app, user_data)
    
    elif choice == '2':
        user_data = create_user_interactive('coordinator')
        if user_data:
            return create_user_from_data(app, user_data)
    
    elif choice == '3':
        user_data = create_user_interactive('volunteer')
        if user_data:
            return create_user_from_data(app, user_data)
    
    elif choice == '4':
        user_data = create_user_interactive('participant')
        if user_data:
            return create_user_from_data(app, user_data)
    
    elif choice == '5':
        print("\n📝 Creating test accounts for all roles...")
        print("You'll be prompted to create one account for each role.\n")
        
        roles = ['admin', 'coordinator', 'volunteer', 'participant']
        created_count = 0
        
        for role in roles:
            user_data = create_user_interactive(role)
            if user_data:
                if create_user_from_data(app, user_data):
                    created_count += 1
            else:
                print(f"⚠️ Skipping {role} account creation")
        
        print(f"\n✅ Created {created_count} out of {len(roles)} accounts")
        return created_count > 0
    
    elif choice == '6':
        print("\n👋 Exiting...")
        return True
    
    else:
        print("\n❌ Invalid choice")
        return False


def quick_setup():
    """Quick setup with predefined test accounts"""
    print("🚀 Quick Setup - Creating Test Accounts")
    print("=" * 50)
    print("\nThis will create the following test accounts:")
    print("1. Admin: admin / Admin123!")
    print("2. Coordinator: coordinator / Coord123!")
    print("3. Volunteer: volunteer / Volun123!")
    print("4. Participant: participant / Parti123!")
    print("\n⚠️  WARNING: These are test accounts with weak passwords.")
    print("   Only use this for development/testing purposes!")
    
    confirm = input("\nProceed with quick setup? (yes/no): ").strip().lower()
    
    if confirm != 'yes':
        print("❌ Quick setup cancelled")
        return False
    
    # Check environment
    if not check_environment():
        return False
    
    try:
        app = create_app()
        print("\n✅ Application initialized successfully")
    except Exception as e:
        print(f"\n❌ Error initializing application: {e}")
        return False
    
    test_accounts = [
        {
            'username': 'admin',
            'email': 'admin@example.com',
            'first_name': 'Admin',
            'last_name': 'User',
            'password': 'Admin123!',
            'role': 'admin'
        },
        {
            'username': 'coordinator',
            'email': 'coordinator@example.com',
            'first_name': 'Coordinator',
            'last_name': 'User',
            'password': 'Coord123!',
            'role': 'coordinator'
        },
        {
            'username': 'volunteer',
            'email': 'volunteer@example.com',
            'first_name': 'Volunteer',
            'last_name': 'User',
            'password': 'Volun123!',
            'role': 'volunteer'
        },
        {
            'username': 'participant',
            'email': 'participant@example.com',
            'first_name': 'Participant',
            'last_name': 'User',
            'password': 'Parti123!',
            'role': 'participant'
        }
    ]
    
    created_count = 0
    for account in test_accounts:
        if create_user_from_data(app, account):
            created_count += 1
    
    print(f"\n✅ Quick setup complete! Created {created_count} test accounts")
    return True


if __name__ == "__main__":
    print("\n" + "="*50)
    print("User Setup Options")
    print("="*50)
    print("1. Interactive setup (create users one by one)")
    print("2. Quick setup (create all test accounts)")
    print("3. Exit")
    
    mode = input("\nSelect mode (1-3): ").strip()
    
    if mode == '1':
        success = setup_users()
    elif mode == '2':
        success = quick_setup()
    elif mode == '3':
        print("\n👋 Exiting...")
        sys.exit(0)
    else:
        print("\n❌ Invalid choice")
        sys.exit(1)
    
    if success:
        print("\n✅ User setup completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ User setup failed!")
        sys.exit(1)
