from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.utils.email_helper import send_password_reset_email
from app.utils.validation import validate_json, sanitize_html
from app.schemas.auth_schemas import UserRegistrationSchema, UserLoginSchema, PasswordResetRequestSchema, PasswordResetSchema
from datetime import datetime, timedelta
import secrets

auth_bp = Blueprint('auth', __name__)

# Role → Dashboard file mapping
ROLE_DASHBOARDS = {
    "admin": "/admin_dashboard.html",
    "coordinator": "/coordinator_dashboard.html",
    "volunteer": "/volunteer_dashboard.html",
    "participant": "/participant_dashboard.html",
}

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        # GET request - show registration form
        if request.content_type == 'application/json':
            return jsonify({'error': 'Method not allowed for API'}), 405
        else:
            return render_template('register.html')
    
    # POST request - handle registration
    # Validate input
    try:
        if request.content_type == 'application/json':
            data = request.get_json()
        else:
            data = request.form.to_dict()
        
        schema = UserRegistrationSchema()
        validated_data = schema.load(data)
    except Exception as err:
        if request.content_type == 'application/json':
            return jsonify({'error': 'Validation failed', 'details': str(err)}), 400
        else:
            flash(f'Validation error: {str(err)}', 'error')
            return redirect(url_for('auth.register'))
    
    # Check if user already exists
    if User.query.filter_by(username=validated_data['username']).first():
        if request.content_type == 'application/json':
            return jsonify({'error': 'Username already exists'}), 400
        else:
            flash('Username already exists', 'error')
            return redirect(url_for('auth.register'))

    if User.query.filter_by(email=validated_data['email']).first():
        if request.content_type == 'application/json':
            return jsonify({'error': 'Email already exists'}), 400
        else:
            flash('Email already exists', 'error')
            return redirect(url_for('auth.register'))

    # Create new user with default role
    new_user = User(
        username=validated_data['username'],
        email=validated_data['email'],
        first_name=sanitize_html(validated_data['first_name']),
        last_name=sanitize_html(validated_data['last_name']),
        role='participant'  # Default role for all new users
    )
    new_user.set_password(validated_data['password'])

    db.session.add(new_user)
    db.session.commit()

    # Generate JWT token
    token = new_user.get_jwt_token()
    redirect_url = ROLE_DASHBOARDS.get(new_user.role, "/dashboard.html")

    if request.content_type == 'application/json':
        return jsonify({
            'message': 'User created successfully',
            'token': token,
            'user': new_user.to_dict(),
            'redirect_url': redirect_url
        }), 201
    else:
        response = redirect(redirect_url)
        response.set_cookie('auth_token', token)
        flash('Registration successful. Redirecting to dashboard...', 'success')
        return response


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Handle form submission
        if request.content_type == 'application/x-www-form-urlencoded':
            data = request.form
        else:
            data = request.get_json()
        
        # Check if data is None
        if data is None:
            if request.content_type == 'application/json':
                return jsonify({'error': 'Invalid JSON data'}), 400
            else:
                flash('Invalid request data', 'error')
                return redirect(url_for('auth.login'))

        # Validate required fields
        if 'username' not in data or 'password' not in data:
            if request.content_type == 'application/json':
                return jsonify({'error': 'Username and password required'}), 400
            else:
                flash('Username and password required', 'error')
                return redirect(url_for('auth.login'))

        # Find user
        user = User.query.filter_by(username=data['username']).first()
        if not user or not user.check_password(data['password']):
            if request.content_type == 'application/json':
                return jsonify({'error': 'Invalid credentials'}), 401
            else:
                flash('Invalid credentials', 'error')
                return redirect(url_for('auth.login'))

        if not user.is_active:
            if request.content_type == 'application/json':
                return jsonify({'error': 'Account is deactivated'}), 401
            else:
                flash('Account is deactivated', 'error')
                return redirect(url_for('auth.login'))

        # Generate JWT token
        token = user.get_jwt_token()
        redirect_url = ROLE_DASHBOARDS.get(user.role, "/dashboard.html")

        if request.content_type == 'application/json':
            return jsonify({
                'message': 'Login successful',
                'token': token,
                'user': user.to_dict(),
                'redirect_url': redirect_url
            }), 200
        else:
            response = redirect(redirect_url)
            response.set_cookie('auth_token', token)
            flash('Login successful. Redirecting to dashboard...', 'success')
            return response

    # GET request - show login form
    if request.content_type == 'application/json':
        return jsonify({'error': 'Method not allowed for API'}), 405
    else:
        return render_template('login.html')


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())  # Convert string back to int
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({'user': user.to_dict()}), 200

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        allowed_fields = [
            'first_name', 'last_name', 'phone', 'date_of_birth', 'gender',
            'student_id', 'department', 'address', 'bio', 'skills', 'interests',
            'emergency_contact', 'preferences'
        ]
        
        for field in allowed_fields:
            if field in data:
                if field in ['skills', 'interests']:
                    # Store as JSON string
                    setattr(user, field, ','.join(data[field]) if isinstance(data[field], list) else data[field])
                elif field in ['emergency_contact', 'preferences']:
                    # Store as JSON string (in a real app, you'd have separate tables)
                    import json
                    setattr(user, field, json.dumps(data[field]) if data[field] else None)
                else:
                    setattr(user, field, data[field])
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile/avatar', methods=['POST'])
@jwt_required()
def upload_avatar():
    """Upload profile avatar"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        if 'avatar' not in request.files:
            return jsonify({'error': 'No avatar file provided'}), 400
        
        file = request.files['avatar']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({'error': 'Invalid file type. Only PNG, JPG, JPEG, and GIF are allowed'}), 400
        
        # In a real implementation, you would:
        # 1. Save the file to a secure location (e.g., AWS S3, local uploads folder)
        # 2. Resize/optimize the image
        # 3. Store the file path/URL in the database
        
        # For now, we'll just simulate success
        # user.profile_picture = f"/uploads/avatars/{user_id}_{file.filename}"
        # db.session.commit()
        
        return jsonify({
            'message': 'Avatar uploaded successfully',
            'avatar_url': f"/uploads/avatars/{user_id}_{file.filename}"
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile/stats', methods=['GET'])
@jwt_required()
def get_profile_stats():
    """Get participant profile statistics"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Import here to avoid circular imports
        from app.models.event import Participation
        from app.models.attendance import Attendance
        from app.models.certificate import Certificate
        
        # Calculate statistics
        total_events = Participation.query.filter_by(user_id=user_id).count()
        
        # Get attendance records for this user
        attended_events = Attendance.query.filter_by(user_id=user_id, status='present').count()
        
        # Calculate attendance rate
        attendance_rate = 0
        if total_events > 0:
            attendance_rate = round((attended_events / total_events) * 100)
        
        # Get certificates count
        total_certificates = Certificate.query.filter_by(user_id=user_id).count()
        
        return jsonify({
            'total_events': total_events,
            'total_certificates': total_certificates,
            'attendance_rate': attendance_rate,
            'attended_events': attended_events
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email') if request.content_type == 'application/x-www-form-urlencoded' else request.get_json().get('email')

        if not email:
            if request.content_type == 'application/json':
                return jsonify({'error': 'Email is required'}), 400
            else:
                flash('Email is required', 'error')
                return render_template('forgot_password.html')

        user = User.query.filter_by(email=email).first()
        if user:
            # Generate reset token
            reset_token = secrets.token_urlsafe(32)
            user.reset_token = reset_token
            user.reset_token_expiry = datetime.utcnow() + timedelta(hours=1)
            db.session.commit()

            # Send reset email
            send_password_reset_email(user.id, reset_token)

        # Always return success to prevent email enumeration
        if request.content_type == 'application/json':
            return jsonify({'message': 'If the email exists, a password reset link has been sent'}), 200
        else:
            flash('If the email exists, a password reset link has been sent', 'success')
            return redirect(url_for('auth.login'))

    return render_template('forgot_password.html')


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    user = User.query.filter_by(reset_token=token).first()

    if not user or user.reset_token_expiry < datetime.utcnow():
        if request.content_type == 'application/json':
            return jsonify({'error': 'Invalid or expired reset token'}), 400
        else:
            flash('Invalid or expired reset token', 'error')
            return redirect(url_for('auth.forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password') if request.content_type == 'application/x-www-form-urlencoded' else request.get_json().get('password')
        confirm_password = request.form.get('confirm_password') if request.content_type == 'application/x-www-form-urlencoded' else None

        if not password:
            if request.content_type == 'application/json':
                return jsonify({'error': 'Password is required'}), 400
            else:
                flash('Password is required', 'error')
                return render_template('reset_password.html', token=token)

        if request.content_type != 'application/json' and password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('reset_password.html', token=token)

        # Update password
        user.set_password(password)
        user.reset_token = None
        user.reset_token_expiry = None
        db.session.commit()

        if request.content_type == 'application/json':
            return jsonify({'message': 'Password reset successfully'}), 200
        else:
            flash('Password reset successfully', 'success')
            return redirect(url_for('auth.login'))

    return render_template('reset_password.html', token=token)
