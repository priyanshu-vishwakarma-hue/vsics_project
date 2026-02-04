from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from datetime import datetime
import json

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True, nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, coordinator, volunteer, participant
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    reset_token = db.Column(db.String(100), unique=True)
    reset_token_expiry = db.Column(db.DateTime)
    
    # Additional profile fields
    phone = db.Column(db.String(20))
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(20))
    address = db.Column(db.Text)
    bio = db.Column(db.Text)
    profile_picture = db.Column(db.String(255))
    
    # Student-specific fields
    student_id = db.Column(db.String(20))
    department = db.Column(db.String(100))
    
    # Skills and interests (stored as comma-separated strings)
    skills = db.Column(db.Text)
    interests = db.Column(db.Text)
    
    # Emergency contact (stored as JSON string)
    emergency_contact = db.Column(db.Text)
    
    # User preferences (stored as JSON string)
    preferences = db.Column(db.Text)
    
    # Relationships
    events_created = db.relationship('Event', backref='coordinator', lazy='dynamic')
    participations = db.relationship('Participation', backref='participant', lazy='dynamic')
    volunteer_assignments = db.relationship('VolunteerAssignment', backref='volunteer', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_jwt_token(self):
        return create_access_token(identity=str(self.id), additional_claims={'role': self.role})
    
    def get_skills_list(self):
        """Get skills as a list"""
        if self.skills:
            return [skill.strip() for skill in self.skills.split(',') if skill.strip()]
        return []
    
    def get_interests_list(self):
        """Get interests as a list"""
        if self.interests:
            return [interest.strip() for interest in self.interests.split(',') if interest.strip()]
        return []
    
    def get_emergency_contact(self):
        """Get emergency contact as a dict"""
        if self.emergency_contact:
            try:
                return json.loads(self.emergency_contact)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def get_preferences(self):
        """Get preferences as a dict"""
        if self.preferences:
            try:
                return json.loads(self.preferences)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'role': self.role,
            'phone': self.phone,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'gender': self.gender,
            'address': self.address,
            'bio': self.bio,
            'profile_picture': self.profile_picture,
            'student_id': self.student_id,
            'department': self.department,
            'skills': self.get_skills_list(),
            'interests': self.get_interests_list(),
            'emergency_contact': self.get_emergency_contact(),
            'preferences': self.get_preferences(),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }
    
    def __repr__(self):
        return f'<User {self.username}>'