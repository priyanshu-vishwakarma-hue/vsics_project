from app import create_app, db
from app.models.user import User
from app.models.event import Event, Participation
from datetime import datetime, date

app = create_app()

with app.app_context():
    # Create test users
    participant1 = User.query.filter_by(username='participant').first()
    if not participant1:
        participant1 = User(
            username='participant',
            email='participant@example.com',
            first_name='John',
            last_name='Doe',
            role='participant'
        )
        participant1.set_password('Parti123!')
        db.session.add(participant1)
    
    participant2 = User.query.filter_by(username='participant2').first()
    if not participant2:
        participant2 = User(
            username='participant2',
            email='participant2@example.com',
            first_name='Jane',
            last_name='Smith',
            role='participant'
        )
        participant2.set_password('Parti123!')
        db.session.add(participant2)
    
    # Create test event
    event = Event.query.filter_by(title='Test Event for Certificates').first()
    if not event:
        admin = User.query.filter_by(username='admin').first()
        event = Event(
            title='Test Event for Certificates',
            description='A test event to generate certificates',
            category='Technical',
            start_date=datetime(2024, 1, 15, 10, 0),
            end_date=datetime(2024, 1, 15, 18, 0),
            venue='Main Hall',
            coordinator_id=admin.id,
            status='completed',
            max_participants=100
        )
        db.session.add(event)
    
    db.session.commit()
    
    # Create participations
    participation1 = Participation.query.filter_by(user_id=participant1.id, event_id=event.id).first()
    if not participation1:
        participation1 = Participation(
            user_id=participant1.id,
            event_id=event.id,
            registered_at=datetime.now(),
            attendance_status='attended'
        )
        db.session.add(participation1)
    
    participation2 = Participation.query.filter_by(user_id=participant2.id, event_id=event.id).first()
    if not participation2:
        participation2 = Participation(
            user_id=participant2.id,
            event_id=event.id,
            registered_at=datetime.now(),
            attendance_status='attended'
        )
        db.session.add(participation2)
    
    db.session.commit()
    
    print(f"Test data created:")
    print(f"- Event: {event.title} (ID: {event.id})")
    print(f"- Participant 1: {participant1.first_name} {participant1.last_name} (ID: {participant1.id})")
    print(f"- Participant 2: {participant2.first_name} {participant2.last_name} (ID: {participant2.id})")