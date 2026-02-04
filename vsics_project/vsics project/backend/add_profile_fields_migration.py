#!/usr/bin/env python3
"""
Database migration script to add profile fields to users table
Run this script to add the new profile fields to existing users table
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from sqlalchemy import text

def add_profile_fields():
    """Add new profile fields to users table"""
    app = create_app()
    
    with app.app_context():
        try:
            # Check if columns already exist
            with db.engine.connect() as conn:
                result = conn.execute(text("PRAGMA table_info(users)"))
                existing_columns = [row[1] for row in result]
            
            # List of new columns to add
            new_columns = [
                ('updated_at', 'DATETIME'),
                ('phone', 'VARCHAR(20)'),
                ('date_of_birth', 'DATE'),
                ('gender', 'VARCHAR(20)'),
                ('address', 'TEXT'),
                ('bio', 'TEXT'),
                ('profile_picture', 'VARCHAR(255)'),
                ('student_id', 'VARCHAR(20)'),
                ('department', 'VARCHAR(100)'),
                ('skills', 'TEXT'),
                ('interests', 'TEXT'),
                ('emergency_contact', 'TEXT'),
                ('preferences', 'TEXT')
            ]
            
            # Add columns that don't exist
            for column_name, column_type in new_columns:
                if column_name not in existing_columns:
                    try:
                        with db.engine.connect() as conn:
                            conn.execute(text(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}"))
                            conn.commit()
                        print(f"✅ Added column: {column_name}")
                    except Exception as e:
                        print(f"❌ Error adding column {column_name}: {e}")
                else:
                    print(f"⚠️  Column {column_name} already exists")
            
            # Set default updated_at for existing users
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("UPDATE users SET updated_at = created_at WHERE updated_at IS NULL"))
                    conn.commit()
                print("✅ Set default updated_at values")
            except Exception as e:
                print(f"❌ Error setting default updated_at: {e}")
            
            print("\n🎉 Profile fields migration completed successfully!")
            
        except Exception as e:
            print(f"❌ Migration failed: {e}")
            return False
    
    return True

if __name__ == '__main__':
    print("🚀 Starting profile fields migration...")
    success = add_profile_fields()
    
    if success:
        print("✅ Migration completed successfully!")
        sys.exit(0)
    else:
        print("❌ Migration failed!")
        sys.exit(1)