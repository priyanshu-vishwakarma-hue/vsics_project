from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models.attendance import Attendance
from app.models.event import Event, Participation
from app.models.user import User
from datetime import datetime

attendance_bp = Blueprint('attendance', __name__)

@attendance_bp.route('/', methods=['POST'])
@jwt_required()
def mark_attendance():
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    if request.content_type == 'application/x-www-form-urlencoded':
        data = request.form
    else:
        data = request.get_json()
    
    # Validate required fields
    required_fields = ['event_id', 'user_id', 'status']
    for field in required_fields:
        if field not in data or not data[field]:
            if request.content_type == 'application/json':
                return jsonify({'error': f'Missing required field: {field}'}), 400
            else:
                flash(f'Missing required field: {field}', 'error')
                return redirect(url_for('events.get_events'))
    
    # Check permissions - only coordinators and admins can mark attendance
    if claims.get('role') not in ['coordinator', 'admin']:
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_events'))
    
    # Check if user is registered for the event
    participation = Participation.query.filter_by(
        user_id=data['user_id'], event_id=data['event_id']
    ).first()
    
    if not participation:
        if request.content_type == 'application/json':
            return jsonify({'error': 'User is not registered for this event'}), 400
        else:
            flash('User is not registered for this event', 'error')
            return redirect(url_for('events.get_event', event_id=data['event_id']))
    
    # Check if attendance already exists
    existing_attendance = Attendance.query.filter_by(
        user_id=data['user_id'], event_id=data['event_id']
    ).first()
    
    if existing_attendance:
        # Update existing attendance
        existing_attendance.status = data['status']
        if data['status'] == 'present' and not existing_attendance.check_in:
            existing_attendance.check_in = datetime.utcnow()
        elif data['status'] == 'absent':
            existing_attendance.check_out = datetime.utcnow()
    else:
        # Create new attendance record
        attendance = Attendance(
            user_id=data['user_id'],
            event_id=data['event_id'],
            status=data['status']
        )
        if data['status'] == 'present':
            attendance.check_in = datetime.utcnow()
        db.session.add(attendance)
    
    # Update participation status
    participation.attendance_status = 'attended' if data['status'] == 'present' else 'absent'
    
    db.session.commit()
    
    if request.content_type == 'application/json':
        return jsonify({
            'message': 'Attendance marked successfully'
        }), 200
    else:
        flash('Attendance marked successfully', 'success')
        return redirect(url_for('events.get_event', event_id=data['event_id']))

@attendance_bp.route('/event/<int:event_id>', methods=['GET'])
@jwt_required()
def get_event_attendance(event_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    event = Event.query.get_or_404(event_id)
    
    # Check permissions - only event coordinator or admin can view attendance
    if event.coordinator_id != user_id and claims.get('role') != 'admin':
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_events'))
    
    attendances = Attendance.query.filter_by(event_id=event_id).all()
    
    if request.content_type == 'application/json':
        return jsonify({
            'attendances': [attendance.to_dict() for attendance in attendances]
        }), 200
    else:
        return render_template('event_attendance.html', 
                             event=event, 
                             attendances=attendances)

@attendance_bp.route('/user/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_attendance(user_id):
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    
    # Users can only view their own attendance unless they're admin/coordinator
    if user_id != current_user_id and claims.get('role') not in ['coordinator', 'admin']:
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_events'))
    
    attendances = Attendance.query.filter_by(user_id=user_id).all()
    
    if request.content_type == 'application/json':
        return jsonify({
            'attendances': [attendance.to_dict() for attendance in attendances]
        }), 200
    else:
        user = User.query.get(user_id)
        return render_template('user_attendance.html', 
                             user=user, 
                             attendances=attendances)


@attendance_bp.route('/', methods=['GET'])
@jwt_required()
def get_all_attendance():
    """List all attendance records with filtering (Admin/Coordinator only)"""
    claims = get_jwt()
    
    # Only admins and coordinators can view all attendance
    if claims.get('role') not in ['admin', 'coordinator']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Get query parameters
    event_id = request.args.get('event_id', type=int)
    user_id = request.args.get('user_id', type=int)
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Build query
    query = Attendance.query
    
    if event_id:
        query = query.filter_by(event_id=event_id)
    if user_id:
        query = query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    
    # Paginate results
    pagination = query.order_by(Attendance.check_in.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    attendances = pagination.items
    
    return jsonify({
        'attendances': [attendance.to_dict() for attendance in attendances],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }), 200


@attendance_bp.route('/export', methods=['GET'])
@jwt_required()
def export_attendance():
    """Export attendance to CSV (Admin/Coordinator only)"""
    claims = get_jwt()
    
    # Only admins and coordinators can export attendance
    if claims.get('role') not in ['admin', 'coordinator']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Get query parameters
    event_id = request.args.get('event_id', type=int)
    format_type = request.args.get('format', 'csv')
    
    # Build query
    query = Attendance.query
    
    if event_id:
        query = query.filter_by(event_id=event_id)
    
    attendances = query.all()
    
    if format_type == 'csv':
        # Generate CSV
        import csv
        from io import StringIO
        
        output = StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['ID', 'User Name', 'Event Title', 'Status', 'Check-in Time', 'Check-out Time'])
        
        # Write data
        for attendance in attendances:
            writer.writerow([
                attendance.id,
                f"{attendance.user.first_name} {attendance.user.last_name}",
                attendance.event.title,
                attendance.status,
                attendance.check_in.isoformat() if attendance.check_in else '',
                attendance.check_out.isoformat() if attendance.check_out else ''
            ])
        
        output.seek(0)
        
        from flask import Response
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=attendance_export.csv'}
        )
    
    return jsonify({'error': 'Unsupported format'}), 400


@attendance_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_attendance_stats():
    """Get attendance statistics (Admin/Coordinator only)"""
    claims = get_jwt()
    
    # Only admins and coordinators can view stats
    if claims.get('role') not in ['admin', 'coordinator']:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    event_id = request.args.get('event_id', type=int)
    
    query = Attendance.query
    if event_id:
        query = query.filter_by(event_id=event_id)
    
    total_records = query.count()
    present_count = query.filter_by(status='present').count()
    absent_count = query.filter_by(status='absent').count()
    late_count = query.filter_by(status='late').count()
    
    attendance_rate = (present_count / total_records * 100) if total_records > 0 else 0
    
    return jsonify({
        'total_records': total_records,
        'present': present_count,
        'absent': absent_count,
        'late': late_count,
        'attendance_rate': round(attendance_rate, 2)
    }), 200
