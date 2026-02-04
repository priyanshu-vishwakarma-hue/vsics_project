#!/usr/bin/env python3
"""
Create test volunteer data for the event management system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User
from app.models.event import Event, VolunteerAssignment
from app.models.certificate import Certificate
from datetime import datetime, timedelta
import random

def create_volunteer_data():
    app = create_app()
    
    with app.app_context():
        print("🔧 Creating volunteer test data...")
        
        # Get or create volunteer users
        volunteers = []
        volunteer_data = [
            {'username': 'volunteer1', 'email': 'volunteer1@example.com', 'first_name': 'Alice', 'last_name': 'Johnson'},
            {'username': 'volunteer2', 'email': 'volunteer2@example.com', 'first_name': 'Bob', 'last_name': 'Smith'},
            {'username': 'volunteer3', 'email': 'volunteer3@example.com', 'first_name': 'Carol', 'last_name': 'Davis'},
        ]
        
        for vol_data in volunteer_data:
            volunteer = User.query.filter_by(username=vol_data['username']).first()
            if not volunteer:
                volunteer = User(
                    username=vol_data['username'],
                    email=vol_data['email'],
                    first_name=vol_data['first_name'],
                    last_name=vol_data['last_name'],
                    role='volunteer',
                    is_active=True
                )
                volunteer.set_password('volunteer123')
                db.session.add(volunteer)
                print(f"✅ Created volunteer: {vol_data['username']}")
            else:
                print(f"📋 Volunteer exists: {vol_data['username']}")
            volunteers.append(volunteer)
        
        db.session.commit()
        
        # Get existing events
        events = Event.query.all()
        if not events:
            print("❌ No events found. Please create events first.")
            return
        
        # Create volunteer assignments
        assignment_tasks = [
            "Registration desk support",
            "Audio/Visual equipment setup",
            "Crowd management and guidance",
            "Event photography and documentation",
            "Refreshment distribution",
            "Technical support for presentations",
            "Venue decoration and setup",
            "Guest reception and coordination",
            "Equipment cleanup and storage",
            "Social media live updates"
        ]
        
        assignments_created = 0
        for volunteer in volunteers:
            # Assign each volunteer to 2-4 random events
            num_assignments = random.randint(2, 4)
            selected_events = random.sample(events, min(num_assignments, len(events)))
            
            for event in selected_events:
                # Check if assignment already exists
                existing = VolunteerAssignment.query.filter_by(
                    user_id=volunteer.id,
                    event_id=event.id
                ).first()
                
                if not existing:
                    assignment = VolunteerAssignment(
                        user_id=volunteer.id,
                        event_id=event.id,
                        tasks=random.choice(assignment_tasks),
                        assigned_at=datetime.utcnow() - timedelta(days=random.randint(1, 30))
                    )
                    db.session.add(assignment)
                    assignments_created += 1
        
        db.session.commit()
        print(f"✅ Created {assignments_created} volunteer assignments")
        
        # Create some certificates for volunteers
        certificates_created = 0
        for volunteer in volunteers:
            # Get completed events (past events) for this volunteer
            completed_assignments = VolunteerAssignment.query.join(Event).filter(
                VolunteerAssignment.user_id == volunteer.id,
                Event.end_date < datetime.utcnow()
            ).all()
            
            # Create certificates for some completed assignments
            for assignment in completed_assignments[:2]:  # Max 2 certificates per volunteer
                existing_cert = Certificate.query.filter_by(
                    user_id=volunteer.id,
                    event_id=assignment.event_id
                ).first()
                
                if not existing_cert:
                    certificate = Certificate(
                        user_id=volunteer.id,
                        event_id=assignment.event_id,
                        certificate_number=f"CERT-VOL-{volunteer.id}-{assignment.event_id}-{random.randint(1000, 9999)}",
                        issue_date=assignment.event.end_date + timedelta(days=random.randint(1, 7)),
                        status='issued',
                        file_path=f'/certificates/volunteer_{volunteer.id}_event_{assignment.event_id}.pdf'
                    )
                    db.session.add(certificate)
                    certificates_created += 1
        
        db.session.commit()
        print(f"✅ Created {certificates_created} volunteer certificates")
        
        # Print summary
        print("\n📊 Volunteer Data Summary:")
        print(f"   • Volunteers: {len(volunteers)}")
        print(f"   • Assignments: {assignments_created}")
        print(f"   • Certificates: {certificates_created}")
        
        # Print login credentials
        print("\n🔑 Volunteer Login Credentials:")
        for vol_data in volunteer_data:
            print(f"   • Username: {vol_data['username']}, Password: volunteer123")
        
        print("\n✅ Volunteer test data created successfully!")

if __name__ == '__main__':
    create_volunteer_data()