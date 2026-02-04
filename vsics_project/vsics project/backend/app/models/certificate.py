from app import db
from datetime import datetime

class Certificate(db.Model):
    __tablename__ = 'certificates'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    certificate_number = db.Column(db.String(50), unique=True, nullable=False)
    issue_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, issued, revoked
    file_path = db.Column(db.String(500))
    issued_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='certificates', foreign_keys=[user_id])
    event = db.relationship('Event', backref='certificates')
    issuer = db.relationship('User', foreign_keys=[issued_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': f"{self.user.first_name} {self.user.last_name}",
            'event_id': self.event_id,
            'event_title': self.event.title,
            'certificate_number': self.certificate_number,
            'issue_date': self.issue_date.isoformat(),
            'status': self.status,
            'file_path': self.file_path,
            'issued_by': self.issued_by,
            'issuer_name': f"{self.issuer.first_name} {self.issuer.last_name}" if self.issuer else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Certificate {self.certificate_number}>'
