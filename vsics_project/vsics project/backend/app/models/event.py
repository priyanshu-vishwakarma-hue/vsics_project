from app import db
from datetime import datetime

class Event(db.Model):
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Cultural, Sports, Technical
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    venue = db.Column(db.String(200), nullable=False)
    max_participants = db.Column(db.Integer, default=100)
    coordinator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected, cancelled, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    participations = db.relationship('Participation', backref='event', lazy='dynamic')
    volunteer_assignments = db.relationship('VolunteerAssignment', backref='event', lazy='dynamic')
    attendances = db.relationship('Attendance', backref='event', lazy='dynamic')
    finances = db.relationship('Finance', backref='event', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'venue': self.venue,
            'max_participants': self.max_participants,
            'coordinator_id': self.coordinator_id,
            'coordinator_name': f"{self.coordinator.first_name} {self.coordinator.last_name}",
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'registered_count': self.participations.count(),
            'participant_count': self.participations.count(),
            'volunteer_count': self.volunteer_assignments.count()
        }
    
    def __repr__(self):
        return f'<Event {self.title}>'

class Participation(db.Model):
    __tablename__ = 'participations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    attendance_status = db.Column(db.String(20), default='registered')  # registered, attended, absent
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'event_id': self.event_id,
            'registered_at': self.registered_at.isoformat(),
            'attendance_status': self.attendance_status,
            'user_name': f"{self.participant.first_name} {self.participant.last_name}",
            'event_title': self.event.title
        }

class VolunteerAssignment(db.Model):
    __tablename__ = 'volunteer_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    tasks = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'event_id': self.event_id,
            'assigned_at': self.assigned_at.isoformat(),
            'tasks': self.tasks,
            'volunteer_name': f"{self.volunteer.first_name} {self.volunteer.last_name}",
            'event_title': self.event.title
        }