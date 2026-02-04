#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.finance import Finance
from app.models.event import Event
from app.models.user import User
from datetime import datetime, date
from decimal import Decimal

def create_test_finance_data():
    app = create_app()
    
    with app.app_context():
        print("Creating test finance data...")
        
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
        
        print(f"Found {len(events)} events for coordinator")
        
        # Create sample finance records for each event
        sample_finances = []
        
        for i, event in enumerate(events[:3]):  # Limit to first 3 events
            # Income transactions
            sample_finances.extend([
                {
                    'event_id': event.id,
                    'type': 'income',
                    'category': 'Registration Fees',
                    'amount': Decimal('5000.00'),
                    'description': f'Registration fees collected for {event.title}',
                    'status': 'approved',
                    'transaction_date': date.today(),
                    'created_by': coordinator.id
                },
                {
                    'event_id': event.id,
                    'type': 'income',
                    'category': 'Sponsorship',
                    'amount': Decimal('10000.00'),
                    'description': f'Sponsorship amount for {event.title}',
                    'status': 'approved',
                    'transaction_date': date.today(),
                    'created_by': coordinator.id
                }
            ])
            
            # Expense transactions
            sample_finances.extend([
                {
                    'event_id': event.id,
                    'type': 'expense',
                    'category': 'Venue',
                    'amount': Decimal('3000.00'),
                    'description': f'Venue booking for {event.title}',
                    'status': 'approved',
                    'transaction_date': date.today(),
                    'created_by': coordinator.id
                },
                {
                    'event_id': event.id,
                    'type': 'expense',
                    'category': 'Equipment',
                    'amount': Decimal('2000.00'),
                    'description': f'Audio/Video equipment for {event.title}',
                    'status': 'approved',
                    'transaction_date': date.today(),
                    'created_by': coordinator.id
                },
                {
                    'event_id': event.id,
                    'type': 'expense',
                    'category': 'Catering',
                    'amount': Decimal('4000.00'),
                    'description': f'Catering services for {event.title}',
                    'status': 'pending',
                    'transaction_date': date.today(),
                    'created_by': coordinator.id
                }
            ])
        
        # Clear existing finance records for coordinator's events
        existing_finances = Finance.query.join(Event).filter(Event.coordinator_id == coordinator.id).all()
        for finance in existing_finances:
            db.session.delete(finance)
        
        # Create new finance records
        for finance_data in sample_finances:
            finance = Finance(**finance_data)
            db.session.add(finance)
        
        db.session.commit()
        print(f"Created {len(sample_finances)} finance records successfully!")
        
        # Print summary
        total_income = sum(f['amount'] for f in sample_finances if f['type'] == 'income')
        total_expenses = sum(f['amount'] for f in sample_finances if f['type'] == 'expense')
        print(f"Total Income: ₹{total_income}")
        print(f"Total Expenses: ₹{total_expenses}")
        print(f"Net Profit: ₹{total_income - total_expenses}")

if __name__ == '__main__':
    create_test_finance_data()