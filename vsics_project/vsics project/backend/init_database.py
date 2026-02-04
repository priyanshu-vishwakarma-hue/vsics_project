#!/usr/bin/env python3
"""Initialize database with all tables"""

from app import create_app, db
from app.models import (
    User, Event, Participation, VolunteerAssignment,
    Attendance, Finance, Budget, Sponsorship,
    Certificate, Announcement
)

app = create_app()

with app.app_context():
    print("Creating database tables...")
    
    # Drop all tables (be careful in production!)
    # db.drop_all()
    
    # Create all tables
    db.create_all()
    
    print("✅ Database tables created successfully!")
    
    # Print table names
    print("\n📊 Created tables:")
    for table in db.metadata.sorted_tables:
        print(f"  - {table.name}")
    
    print("\n✅ Database initialization complete!")
