#!/usr/bin/env python3
"""
Reset Users Script - Delete all users and recreate test accounts
"""

import os
import sys

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models.user import User


def reset_users():
    """Delete all users and recreate test accounts"""
    print("🔄 Resetting Users")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
        # Delete all existing users
        deleted_count = User.query.delete()
        db.session.commit()
        print(f"🗑️  Deleted {deleted_count} existing users")
        
        # Test accounts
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
        
        print("\n📝 Creating new test users...")
        for account in test_accounts:
            user = User(
                username=account['username'],
                email=account['email'],
                first_name=account['first_name'],
                last_name=account['last_name'],
                role=account['role'],
                is_active=True
            )
            user.set_password(account['password'])
            
            db.session.add(user)
            print(f"✅ Created {account['role']:12} | Username: {account['username']:15} | Password: {account['password']}")
        
        db.session.commit()
        
        print("\n" + "=" * 60)
        print("✅ Users reset successfully!")
        print("=" * 60)
        
        print("\n🔐 Test Account Credentials:")
        print("-" * 60)
        for account in test_accounts:
            print(f"Role: {account['role']:12} | Username: {account['username']:15} | Password: {account['password']}")
        print("-" * 60)


if __name__ == "__main__":
    try:
        reset_users()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error resetting users: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
