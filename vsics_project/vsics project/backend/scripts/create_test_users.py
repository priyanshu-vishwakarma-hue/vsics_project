#!/usr/bin/env python3
"""
Quick Test User Creation Script

This script creates test users for all roles without prompting.
Use this for quick development/testing setup.
"""

import os
import sys

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models.user import User


def create_test_users():
    """Create test users for all roles"""
    print("🚀 Creating Test Users")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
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
        
        created_count = 0
        skipped_count = 0
        
        for account in test_accounts:
            # Check if user already exists
            existing_user = User.query.filter_by(username=account['username']).first()
            if existing_user:
                print(f"⚠️  User '{account['username']}' already exists - skipping")
                skipped_count += 1
                continue
            
            # Create user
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
            db.session.commit()
            
            print(f"✅ Created {account['role']:12} | Username: {account['username']:15} | Password: {account['password']}")
            created_count += 1
        
        print("\n" + "=" * 60)
        print(f"📊 Summary: Created {created_count} users, Skipped {skipped_count} existing users")
        print("=" * 60)
        
        if created_count > 0:
            print("\n🔐 Test Account Credentials:")
            print("-" * 60)
            for account in test_accounts:
                if not User.query.filter_by(username=account['username']).first():
                    continue
                print(f"Role: {account['role']:12} | Username: {account['username']:15} | Password: {account['password']}")
            print("-" * 60)
            print("\n⚠️  WARNING: These are test accounts with weak passwords.")
            print("   Change passwords before deploying to production!")
        
        return created_count > 0


if __name__ == "__main__":
    try:
        success = create_test_users()
        if success:
            print("\n✅ Test users created successfully!")
            sys.exit(0)
        else:
            print("\n⚠️  No new users were created")
            sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error creating test users: {e}")
        sys.exit(1)
