#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.announcement import Announcement
from app.models.event import Event
from app.models.user import User
from datetime import datetime

def create_test_announcements():
    app = create_app()
    
    with app.app_context():
        print("Creating test announcements...")
        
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
        
        # Clear existing announcements
        existing_announcements = Announcement.query.filter_by(author_id=coordinator.id).all()
        for announcement in existing_announcements:
            db.session.delete(announcement)
        
        # Create sample announcements
        sample_announcements = [
            {
                'title': 'URGENT: Security Alert',
                'content': 'Please change your passwords immediately due to a security update in our system.',
                'priority': 'urgent',
                'author_id': coordinator.id,
                'target_audience': 'all',
                'is_active': True
            },
            {
                'title': 'Cultural Fest Registration Open',
                'content': 'Registration for the Annual Cultural Fest 2024 is now open. Don\'t miss this exciting opportunity!',
                'priority': 'high',
                'author_id': coordinator.id,
                'target_audience': 'participants',
                'is_active': True
            },
            {
                'title': 'Updated: System Maintenance',
                'content': 'The system will be undergoing maintenance on Sunday from 2 AM to 6 AM. Please plan accordingly.',
                'priority': 'medium',
                'author_id': coordinator.id,
                'target_audience': 'all',
                'is_active': True
            }
        ]
        
        # Create announcements
        for announcement_data in sample_announcements:
            announcement = Announcement(**announcement_data)
            db.session.add(announcement)
        
        db.session.commit()
        print(f"Created {len(sample_announcements)} announcements successfully!")

if __name__ == '__main__':
    create_test_announcements()