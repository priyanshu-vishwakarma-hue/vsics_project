#!/usr/bin/env python3
"""
Create Test Attendance Records
"""

import os
import sys
from datetime import datetime, timedelta

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models.user import User
from app.models.event import Event, Participation
from app.models.attendance import Attendance


def create_test_attendance():
    """Create test attendance records"""
    print("🎯 Creating Test Attendance Records")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
        # Get existing users and events
        users = User.query.all()
        events = Event.query.all()
        
        if not users:
            print("❌ No users found. Please create test users first.")
            return False
            
        if not events:
            print("❌ No events found. Please create test events first.")
            return False
        
        print(f"📊 Found {len(users)} users and {len(events)} events")
        
        created_count = 0
        
        # Create participations and attendance for each user-event combination
        for event in events:
            for user in users:
                # Skip if participation already exists
                existing_participation = Participation.query.filter_by(
                    user_id=user.id, event_id=event.id
                ).first()
                
                if not existing_participation:
                    # Create participation
                    participation = Participation(
                        user_id=user.id,
                        event_id=event.id,
                        registered_at=datetime.utcnow() - timedelta(days=5),
                        attendance_status='registered'
                    )
                    db.session.add(participation)
                
                # Skip if attendance already exists
                existing_attendance = Attendance.query.filter_by(
                    user_id=user.id, event_id=event.id
                ).first()
                
                if not existing_attendance:
                    # Create attendance record
                    import random
                    statuses = ['present', 'absent', 'late']
                    status = random.choice(statuses)
                    
                    attendance = Attendance(
                        user_id=user.id,
                        event_id=event.id,
                        status=status,
                        check_in=datetime.utcnow() - timedelta(hours=2) if status in ['present', 'late'] else None,
                        check_out=datetime.utcnow() - timedelta(hours=1) if status == 'present' else None
                    )
                    db.session.add(attendance)
                    created_count += 1
                    
                    print(f"✅ Created attendance: {user.first_name} {user.last_name} -> {event.title} ({status})")
        
        db.session.commit()
        
        print("\n" + "=" * 60)
        print(f"📊 Summary: Created {created_count} attendance records")
        print("=" * 60)
        
        return created_count > 0


if __name__ == "__main__":
    try:
        success = create_test_attendance()
        if success:
            print("\n✅ Test attendance records created successfully!")
            sys.exit(0)
        else:
            print("\n⚠️  No new attendance records were created")
            sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error creating test attendance: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)