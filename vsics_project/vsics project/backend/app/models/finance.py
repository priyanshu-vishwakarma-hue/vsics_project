from app import db
from datetime import datetime
from decimal import Decimal

class Finance(db.Model):
    __tablename__ = 'finances'
    
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # income, expense
    category = db.Column(db.String(100), nullable=False)  # registration_fees, sponsorship, venue, equipment, etc.
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, completed, cancelled
    transaction_date = db.Column(db.Date, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    creator = db.relationship('User', backref='finance_transactions', foreign_keys=[created_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'event_id': self.event_id,
            'event_title': self.event.title if self.event else None,
            'type': self.type,
            'category': self.category,
            'amount': float(self.amount),
            'description': self.description,
            'status': self.status,
            'transaction_date': self.transaction_date.isoformat(),
            'created_by': self.created_by,
            'creator_name': f"{self.creator.first_name} {self.creator.last_name}",
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Finance {self.type} {self.amount} for Event {self.event_id}>'

class Budget(db.Model):
    __tablename__ = 'budgets'
    
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    allocated_amount = db.Column(db.Numeric(10, 2), nullable=False)
    spent_amount = db.Column(db.Numeric(10, 2), default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    event = db.relationship('Event', backref='budgets')
    
    def to_dict(self):
        return {
            'id': self.id,
            'event_id': self.event_id,
            'event_title': self.event.title,
            'category': self.category,
            'allocated_amount': float(self.allocated_amount),
            'spent_amount': float(self.spent_amount),
            'remaining_amount': float(self.allocated_amount - self.spent_amount),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Budget {self.category} for Event {self.event_id}>'


class Sponsorship(db.Model):
    __tablename__ = 'sponsorships'
    
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    sponsor_name = db.Column(db.String(200), nullable=False)
    sponsor_contact = db.Column(db.String(200))
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    sponsorship_type = db.Column(db.String(50))  # platinum, gold, silver, bronze, etc.
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, received
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    event = db.relationship('Event', backref='sponsorships')
    
    def to_dict(self):
        return {
            'id': self.id,
            'event_id': self.event_id,
            'event_title': self.event.title,
            'sponsor_name': self.sponsor_name,
            'sponsor_contact': self.sponsor_contact,
            'amount': float(self.amount),
            'sponsorship_type': self.sponsorship_type,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Sponsorship {self.sponsor_name} for Event {self.event_id}>'
