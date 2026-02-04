#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.attendance import Attendance
from app.models.event import Event
from app.models.user import User
from datetime import datetime
import random

def create_test_attendance_data():
    app = create_app()
    
    with app.app_context():
        print("Creating test attendance data for coordinator...")
        
        # Get coordinator user
        coordinator = User.query.filter_by(username='coordinator').first()
        if not coordinator:
            print("Coordinator user not found!")
            return
        
        # Get coordinator's events
        events = Event.query.filter_by(coordinator_id=coordinator.id).all()
        if not events:
            print("No events found for coordinator!")
            return
        
        # Get some users to create attendance for
        users = User.query.filter(User.role.in_(['participant', 'volunteer'])).limit(10).all()
        if not users:
            print("No participants/volunteers found!")
            return
        
        print(f"Found {len(events)} events and {len(users)} users")
        
        # Clear existing attendance for coordinator's events
        existing_attendance = Attendance.query.join(Event).filter(Event.coordinator_id == coordinator.id).all()
        for attendance in existing_attendance:
            db.session.delete(attendance)
        
        # Create attendance records
        attendance_records = []
        statuses = ['present', 'absent', 'late']
        
        for event in events:
            # Create attendance for random users
            selected_users = random.sample(users, min(len(users), 8))  # Select up to 8 users
            
            for user in selected_users:
                status = random.choice(statuses)
                
                attendance = Attendance(
                    user_id=user.id,
                    event_id=event.id,
                    status=status,
                    check_in=datetime.now() if status in ['present', 'late'] else None
                )
                
                attendance_records.append(attendance)
                db.session.add(attendance)
        
        db.session.commit()
        print(f"Created {len(attendance_records)} attendance records successfully!")
        
        # Print summary
        present_count = len([a for a in attendance_records if a.status == 'present'])
        absent_count = len([a for a in attendance_records if a.status == 'absent'])
        late_count = len([a for a in attendance_records if a.status == 'late'])
        
        print(f"Present: {present_count}")
        print(f"Absent: {absent_count}")
        print(f"Late: {late_count}")
        print(f"Attendance Rate: {((present_count + late_count) / len(attendance_records) * 100):.1f}%")

if __name__ == '__main__':
    create_test_attendance_data()