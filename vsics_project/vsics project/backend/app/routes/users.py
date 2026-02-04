from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models.user import User
from app.utils.validation import sanitize_html
from werkzeug.security import generate_password_hash

users_bp = Blueprint('users', __name__)


@users_bp.route('/', methods=['GET'])
@jwt_required()
def get_users():
    """List all users with filtering and pagination (Admin only)"""
    claims = get_jwt()
    
    # Only admins can list all users
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Get query parameters
    role = request.args.get('role')
    status = request.args.get('status')
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Build query
    query = User.query
    
    if role:
        query = query.filter_by(role=role)
    if status:
        is_active = status.lower() == 'active'
        query = query.filter_by(is_active=is_active)
    if search:
        query = query.filter(
            (User.username.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%')) |
            (User.first_name.ilike(f'%{search}%')) |
            (User.last_name.ilike(f'%{search}%'))
        )
    
    # Paginate results
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    users = pagination.items
    
    return jsonify({
        'users': [user.to_dict() for user in users],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200


@users_bp.route('/', methods=['POST'])
@jwt_required()
def create_user():
    """Create new user (Admin only)"""
    claims = get_jwt()
    
    # Only admins can create users
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['username', 'email', 'password', 'first_name', 'last_name', 'role']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Check if username already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    # Check if email already exists
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    # Validate role
    valid_roles = ['admin', 'coordinator', 'volunteer', 'participant']
    if data['role'] not in valid_roles:
        return jsonify({'error': f'Invalid role. Must be one of: {", ".join(valid_roles)}'}), 400
    
    # Create new user
    new_user = User(
        username=data['username'],
        email=data['email'],
        first_name=sanitize_html(data['first_name']),
        last_name=sanitize_html(data['last_name']),
        role=data['role'],
        is_active=data.get('is_active', True)
    )
    new_user.set_password(data['password'])
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({
        'message': 'User created successfully',
        'user': new_user.to_dict()
    }), 201


@users_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Get user details (Admin or own profile)"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    
    # Users can only view their own profile unless they're admin
    if user_id != current_user_id and claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    user = User.query.get_or_404(user_id)
    
    return jsonify({
        'user': user.to_dict()
    }), 200


@users_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """Update user (Admin or own profile with limited fields)"""
    current_user_id = int(get_jwt_identity())
    claims = get_jwt()
    
    user = User.query.get_or_404(user_id)
    
    # Check permissions
    is_admin = claims.get('role') == 'admin'
    is_own_profile = user_id == current_user_id
    
    if not is_admin and not is_own_profile:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    data = request.get_json()
    
    # Fields that anyone can update on their own profile
    if 'first_name' in data:
        user.first_name = sanitize_html(data['first_name'])
    if 'last_name' in data:
        user.last_name = sanitize_html(data['last_name'])
    if 'email' in data:
        # Check if email is already taken by another user
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user and existing_user.id != user_id:
            return jsonify({'error': 'Email already exists'}), 400
        user.email = data['email']
    
    # Password change
    if 'password' in data and data['password']:
        user.set_password(data['password'])
    
    # Admin-only fields
    if is_admin:
        if 'role' in data:
            valid_roles = ['admin', 'coordinator', 'volunteer', 'participant']
            if data['role'] not in valid_roles:
                return jsonify({'error': f'Invalid role. Must be one of: {", ".join(valid_roles)}'}), 400
            user.role = data['role']
        
        if 'is_active' in data:
            user.is_active = data['is_active']
        
        if 'username' in data:
            # Check if username is already taken by another user
            existing_user = User.query.filter_by(username=data['username']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'error': 'Username already exists'}), 400
            user.username = data['username']
    
    db.session.commit()
    
    return jsonify({
        'message': 'User updated successfully',
        'user': user.to_dict()
    }), 200


@users_bp.route('/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """Deactivate user (Admin only)"""
    claims = get_jwt()
    
    # Only admins can deactivate users
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deactivating themselves
    current_user_id = int(get_jwt_identity())
    if user_id == current_user_id:
        return jsonify({'error': 'Cannot deactivate your own account'}), 400
    
    # Soft delete - just deactivate
    user.is_active = False
    db.session.commit()
    
    return jsonify({
        'message': 'User deactivated successfully'
    }), 200


@users_bp.route('/<int:user_id>/activate', methods=['PUT'])
@jwt_required()
def activate_user(user_id):
    """Activate user (Admin only)"""
    claims = get_jwt()
    
    # Only admins can activate users
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    user = User.query.get_or_404(user_id)
    
    user.is_active = True
    db.session.commit()
    
    return jsonify({
        'message': 'User activated successfully',
        'user': user.to_dict()
    }), 200


@users_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_user_stats():
    """Get user statistics (Admin only)"""
    claims = get_jwt()
    
    # Only admins can view stats
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    inactive_users = User.query.filter_by(is_active=False).count()
    
    users_by_role = {
        'admin': User.query.filter_by(role='admin').count(),
        'coordinator': User.query.filter_by(role='coordinator').count(),
        'volunteer': User.query.filter_by(role='volunteer').count(),
        'participant': User.query.filter_by(role='participant').count()
    }
    
    return jsonify({
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'users_by_role': users_by_role
    }), 200
