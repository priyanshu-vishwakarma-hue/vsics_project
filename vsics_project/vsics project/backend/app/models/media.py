from app import db
from datetime import datetime
import os
from flask import current_app

class Media(db.Model):
    __tablename__ = 'media'
    
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50), nullable=False)  # image, video
    mime_type = db.Column(db.String(100), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    uploader_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_approved = db.Column(db.Boolean, default=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    description = db.Column(db.Text)
    
    # Relationships
    event = db.relationship('Event', backref=db.backref('media', lazy=True))
    uploader = db.relationship('User', backref=db.backref('uploaded_media', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'event_id': self.event_id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_type': self.file_type,
            'mime_type': self.mime_type,
            'file_size': self.file_size,
            'uploader_id': self.uploader_id,
            'uploader_name': f"{self.uploader.first_name} {self.uploader.last_name}",
            'is_approved': self.is_approved,
            'uploaded_at': self.uploaded_at.isoformat(),
            'description': self.description,
            'event_title': self.event.title,
            'url': f"/media/file/{self.event_id}/{self.filename}"
        }
    
    def get_file_path(self):
        return os.path.join(
            current_app.config['UPLOAD_FOLDER'], 
            str(self.event_id), 
            self.filename
        )
    
    def __repr__(self):
        return f'<Media {self.original_filename}>'