from flask import Blueprint, request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models.media import Media
from app.models.event import Event
from app.models.user import User
from app.utils.file_handler import SecureFileHandler
from app.utils.validation import validate_json
import os
from datetime import datetime

media_bp = Blueprint('media', __name__)

@media_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_media():
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    # Check if user has permission to upload media
    if claims.get('role') not in ['admin', 'coordinator', 'volunteer']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Check if the post request has the file part
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    # Get form data
    event_id = request.form.get('event_id')
    description = request.form.get('description', '')
    
    if not event_id:
        return jsonify({'error': 'Event ID is required'}), 400
    
    # Check if event exists
    event = Event.query.get(event_id)
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    # Check if user has permission to upload media for this event
    if event.coordinator_id != user_id and claims.get('role') not in ['admin', 'coordinator']:
        return jsonify({'error': 'Insufficient permissions for this event'}), 403
    
    # Use secure file handler
    file_handler = SecureFileHandler()
    
    # Validate and save file
    success, message, file_info = file_handler.save_file(
        file, 
        subfolder=str(event_id),
        user_id=user_id
    )
    
    if not success:
        return jsonify({'error': message}), 400
    
    # Scan for malware
    is_clean, scan_message = file_handler.scan_for_malware(file_info['file_path'])
    if not is_clean:
        # Delete the file if malware detected
        file_handler.delete_file(file_info['file_path'])
        return jsonify({'error': f'File rejected: {scan_message}'}), 400
    
    # Create media record
    media = Media(
        event_id=event_id,
        filename=file_info['stored_filename'],
        original_filename=file_info['original_filename'],
        file_type=file_info['file_category'],
        mime_type=file_info['mime_type'],
        file_size=file_info['file_size'],
        uploader_id=user_id,
        description=description,
        is_approved=(claims.get('role') in ['admin', 'coordinator'])  # Auto-approve for admins/coordinators
    )
    
    db.session.add(media)
    db.session.commit()
    
    return jsonify({
        'message': 'File uploaded successfully',
        'media': media.to_dict()
    }), 201

@media_bp.route('/event/<int:event_id>', methods=['GET'])
def get_event_media(event_id):
    # Check if event exists
    event = Event.query.get_or_404(event_id)
    
    # Only show approved media for non-authenticated users
    user_id = get_jwt_identity() if request.cookies.get('auth_token') else None
    claims = get_jwt() if request.cookies.get('auth_token') else {}
    
    if user_id and claims.get('role') in ['admin', 'coordinator']:
        # Show all media for admins and coordinators
        media_list = Media.query.filter_by(event_id=event_id).all()
    else:
        # Show only approved media for others
        media_list = Media.query.filter_by(event_id=event_id, is_approved=True).all()
    
    return jsonify({
        'media': [media.to_dict() for media in media_list]
    }), 200

@media_bp.route('/event', methods=['GET'])
def get_all_media():
    # Only show approved media for non-authenticated users
    user_id = get_jwt_identity() if request.cookies.get('auth_token') else None
    claims = get_jwt() if request.cookies.get('auth_token') else {}
    
    if user_id and claims.get('role') in ['admin', 'coordinator']:
        # Show all media for admins and coordinators
        media_list = Media.query.all()
    else:
        # Show only approved media for others
        media_list = Media.query.filter_by(is_approved=True).all()
    
    return jsonify({
        'media': [media.to_dict() for media in media_list]
    }), 200

@media_bp.route('/<int:media_id>', methods=['GET'])
def get_media(media_id):
    media = Media.query.get_or_404(media_id)
    
    # Check if media is approved or user has permission
    user_id = get_jwt_identity() if request.cookies.get('auth_token') else None
    claims = get_jwt() if request.cookies.get('auth_token') else {}
    
    if not media.is_approved and not (user_id and claims.get('role') in ['admin', 'coordinator']):
        return jsonify({'error': 'Media not found'}), 404
    
    return jsonify({
        'media': media.to_dict()
    }), 200

@media_bp.route('/<int:media_id>', methods=['DELETE'])
@jwt_required()
def delete_media(media_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    media = Media.query.get_or_404(media_id)
    
    # Check permissions - only admin, coordinator, or uploader can delete
    if media.uploader_id != user_id and claims.get('role') not in ['admin', 'coordinator']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Check if user has permission for this event
    if media.event.coordinator_id != user_id and claims.get('role') not in ['admin']:
        return jsonify({'error': 'Insufficient permissions for this event'}), 403
    
    # Delete the file
    try:
        os.remove(media.get_file_path())
    except OSError:
        pass  # File might not exist, but we'll still delete the record
    
    # Delete the record
    db.session.delete(media)
    db.session.commit()
    
    return jsonify({
        'message': 'Media deleted successfully'
    }), 200

@media_bp.route('/<int:media_id>/approve', methods=['POST'])
@jwt_required()
def approve_media(media_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    # Only admins and coordinators can approve media
    if claims.get('role') not in ['admin', 'coordinator']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    media = Media.query.get_or_404(media_id)
    
    # Check if user has permission for this event
    if media.event.coordinator_id != user_id and claims.get('role') not in ['admin']:
        return jsonify({'error': 'Insufficient permissions for this event'}), 403
    
    media.is_approved = True
    db.session.commit()
    
    return jsonify({
        'message': 'Media approved successfully',
        'media': media.to_dict()
    }), 200

@media_bp.route('/file/<int:event_id>/<filename>', methods=['GET'])
def serve_media_file(event_id, filename):
    # Check if media exists
    media = Media.query.filter_by(event_id=event_id, filename=filename).first_or_404()
    
    # Check if media is approved or user has permission
    user_id = get_jwt_identity() if request.cookies.get('auth_token') else None
    claims = get_jwt() if request.cookies.get('auth_token') else {}
    
    if not media.is_approved and not (user_id and claims.get('role') in ['admin', 'coordinator']):
        return jsonify({'error': 'Media not found'}), 404
    
    # Serve the file
    return send_file(media.get_file_path())