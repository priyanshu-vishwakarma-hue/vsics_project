from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func, case
from datetime import datetime
from app import db
from app.models.announcement import Announcement
from app.models.user import User

announcements_bp = Blueprint('announcements', __name__)

@announcements_bp.route('/', methods=['GET'])
@jwt_required()
def list_announcements():
    """List all announcements with filtering"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    priority = request.args.get('priority')
    target_audience = request.args.get('target_audience')
    format_type = request.args.get('format', 'json')
    
    # Build query - filter by target audience based on user role
    user = User.query.get(user_id)
    user_role = user.role if user else 'participant'
    
    query = Announcement.query.filter_by(is_active=True)
    
    # Filter by target audience - users see announcements for their role or 'all'
    if claims.get('role') != 'admin':
        query = query.filter(
            (Announcement.target_audience == 'all') | 
            (Announcement.target_audience == user_role)
        )
    
    # Apply additional filters
    if priority:
        query = query.filter_by(priority=priority)
    if target_audience and claims.get('role') == 'admin':
        query = query.filter_by(target_audience=target_audience)
    
    # Order by priority (urgent first) then by creation date
    query = query.order_by(
        case(
            (Announcement.priority == 'urgent', 4),
            (Announcement.priority == 'high', 3),
            (Announcement.priority == 'medium', 2),
            (Announcement.priority == 'low', 1),
            else_=2
        ).desc(),
        Announcement.created_at.desc()
    )
    
    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    announcements = pagination.items
    
    if format_type == 'json':
        return jsonify({
            'announcements': [announcement.to_dict() for announcement in announcements],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        }), 200
    else:
        return render_template('announcements_list.html',
                             announcements=announcements,
                             pagination=pagination)

@announcements_bp.route('/', methods=['POST'])
@jwt_required()
def create_announcement():
    """Create a new announcement"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    
    # Only admins can create announcements
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['title', 'content']
    for field in required_fields:
        if field not in data or not data[field].strip():
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Validate priority
    valid_priorities = ['low', 'medium', 'high', 'urgent']
    priority = data.get('priority', 'medium')
    if priority not in valid_priorities:
        return jsonify({'error': f'Priority must be one of: {", ".join(valid_priorities)}'}), 400
    
    # Validate target audience
    valid_audiences = ['all', 'coordinators', 'volunteers', 'participants']
    target_audience = data.get('target_audience', 'all')
    if target_audience not in valid_audiences:
        return jsonify({'error': f'Target audience must be one of: {", ".join(valid_audiences)}'}), 400
    
    # Create new announcement
    announcement = Announcement(
        title=data['title'].strip(),
        content=data['content'].strip(),
        priority=priority,
        author_id=user_id,
        target_audience=target_audience,
        is_active=True
    )
    
    db.session.add(announcement)
    db.session.commit()
    
    return jsonify({
        'message': 'Announcement created successfully',
        'announcement': announcement.to_dict()
    }), 201

@announcements_bp.route('/<int:announcement_id>', methods=['GET'])
@jwt_required()
def get_announcement(announcement_id):
    """Get a specific announcement"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    announcement = Announcement.query.get_or_404(announcement_id)
    
    # Check if user can view this announcement
    user = User.query.get(user_id)
    user_role = user.role if user else 'participant'
    
    # Admins can view all, others can only view announcements for their role or 'all'
    if claims.get('role') != 'admin':
        if announcement.target_audience not in ['all', user_role]:
            return jsonify({'error': 'Insufficient permissions'}), 403
    
    return jsonify(announcement.to_dict()), 200

@announcements_bp.route('/<int:announcement_id>', methods=['PUT'])
@jwt_required()
def update_announcement(announcement_id):
    """Update an announcement"""
    claims = get_jwt()
    user_id = get_jwt_identity()
    
    # Only admins can update announcements
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    announcement = Announcement.query.get_or_404(announcement_id)
    data = request.get_json()
    
    # Update fields if provided
    if 'title' in data:
        if not data['title'].strip():
            return jsonify({'error': 'Title cannot be empty'}), 400
        announcement.title = data['title'].strip()
    
    if 'content' in data:
        if not data['content'].strip():
            return jsonify({'error': 'Content cannot be empty'}), 400
        announcement.content = data['content'].strip()
    
    if 'priority' in data:
        valid_priorities = ['low', 'medium', 'high', 'urgent']
        if data['priority'] not in valid_priorities:
            return jsonify({'error': f'Priority must be one of: {", ".join(valid_priorities)}'}), 400
        announcement.priority = data['priority']
    
    if 'target_audience' in data:
        valid_audiences = ['all', 'coordinators', 'volunteers', 'participants']
        if data['target_audience'] not in valid_audiences:
            return jsonify({'error': f'Target audience must be one of: {", ".join(valid_audiences)}'}), 400
        announcement.target_audience = data['target_audience']
    
    if 'is_active' in data:
        announcement.is_active = bool(data['is_active'])
    
    # Update timestamp
    announcement.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Announcement updated successfully',
        'announcement': announcement.to_dict()
    }), 200

@announcements_bp.route('/<int:announcement_id>', methods=['DELETE'])
@jwt_required()
def delete_announcement(announcement_id):
    """Delete an announcement"""
    claims = get_jwt()
    
    # Only admins can delete announcements
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    announcement = Announcement.query.get_or_404(announcement_id)
    
    db.session.delete(announcement)
    db.session.commit()
    
    return jsonify({
        'message': 'Announcement deleted successfully'
    }), 200

@announcements_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_announcement_stats():
    """Get announcement statistics"""
    claims = get_jwt()
    
    # Only admins can view stats
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Count announcements by priority
    priority_stats = db.session.query(
        Announcement.priority,
        func.count(Announcement.id).label('count')
    ).filter_by(is_active=True).group_by(Announcement.priority).all()
    
    # Count announcements by target audience
    audience_stats = db.session.query(
        Announcement.target_audience,
        func.count(Announcement.id).label('count')
    ).filter_by(is_active=True).group_by(Announcement.target_audience).all()
    
    # Total counts
    total_active = Announcement.query.filter_by(is_active=True).count()
    total_inactive = Announcement.query.filter_by(is_active=False).count()
    
    return jsonify({
        'total_active': total_active,
        'total_inactive': total_inactive,
        'by_priority': [{'priority': priority, 'count': count} for priority, count in priority_stats],
        'by_audience': [{'audience': audience, 'count': count} for audience, count in audience_stats]
    }), 200