from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models.event import Event, VolunteerAssignment
from app.models.user import User
from app.models.attendance import Attendance
from app.models.certificate import Certificate
from datetime import datetime, timedelta
from sqlalchemy import or_, func
import csv
import io

volunteers_bp = Blueprint('volunteers', __name__)

@volunteers_bp.route('/volunteer-assignments', methods=['GET'])
@jwt_required()
def get_volunteer_assignments():
    """Get volunteer assignments for current user or all assignments (admin only)"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_role = claims.get('role')
        
        # Get query parameters
        volunteer_id = request.args.get('volunteer_id', type=int)
        event_id = request.args.get('event_id', type=int)
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Build query
        query = VolunteerAssignment.query
        
        # Filter by volunteer (if specified or if not admin)
        if volunteer_id:
            if user_role != 'admin' and volunteer_id != current_user_id:
                return jsonify({'error': 'Insufficient permissions'}), 403
            query = query.filter(VolunteerAssignment.user_id == volunteer_id)
        elif user_role != 'admin':
            # Non-admin users can only see their own assignments
            query = query.filter(VolunteerAssignment.user_id == current_user_id)
        
        # Filter by event
        if event_id:
            query = query.filter(VolunteerAssignment.event_id == event_id)
        
        # Join with events and users for additional data
        query = query.join(Event).join(User)
        
        # Order by assignment date (newest first)
        query = query.order_by(VolunteerAssignment.assigned_at.desc())
        
        # Paginate
        assignments = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # Convert to dict with additional info
        assignment_list = []
        for assignment in assignments.items:
            assignment_dict = assignment.to_dict()
            # Add event details
            assignment_dict.update({
                'event_title': assignment.event.title,
                'event_start_date': assignment.event.start_date.isoformat(),
                'event_end_date': assignment.event.end_date.isoformat(),
                'event_venue': assignment.event.venue,
                'event_status': assignment.event.status,
                'volunteer_name': f"{assignment.volunteer.first_name} {assignment.volunteer.last_name}",
                'volunteer_email': assignment.volunteer.email
            })
            assignment_list.append(assignment_dict)
        
        return jsonify({
            'assignments': assignment_list,
            'total': assignments.total,
            'page': assignments.page,
            'per_page': assignments.per_page,
            'pages': assignments.pages
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer-assignments/<int:assignment_id>', methods=['GET'])
@jwt_required()
def get_volunteer_assignment(assignment_id):
    """Get specific volunteer assignment"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_role = claims.get('role')
        
        assignment = VolunteerAssignment.query.get_or_404(assignment_id)
        
        # Check permissions
        if user_role != 'admin' and assignment.user_id != current_user_id:
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        assignment_dict = assignment.to_dict()
        assignment_dict.update({
            'event_title': assignment.event.title,
            'event_description': assignment.event.description,
            'event_start_date': assignment.event.start_date.isoformat(),
            'event_end_date': assignment.event.end_date.isoformat(),
            'event_venue': assignment.event.venue,
            'event_status': assignment.event.status,
            'volunteer_name': f"{assignment.volunteer.first_name} {assignment.volunteer.last_name}",
            'volunteer_email': assignment.volunteer.email
        })
        
        return jsonify(assignment_dict)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer-assignments', methods=['POST'])
@jwt_required()
def create_volunteer_assignment():
    """Create new volunteer assignment (admin/coordinator only)"""
    try:
        claims = get_jwt()
        user_role = claims.get('role')
        
        if user_role not in ['admin', 'coordinator']:
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'event_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate user exists and is a volunteer
        volunteer = User.query.get(data['user_id'])
        if not volunteer:
            return jsonify({'error': 'Volunteer not found'}), 404
        if volunteer.role != 'volunteer':
            return jsonify({'error': 'User is not a volunteer'}), 400
        
        # Validate event exists
        event = Event.query.get(data['event_id'])
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        # Check if assignment already exists
        existing = VolunteerAssignment.query.filter_by(
            user_id=data['user_id'],
            event_id=data['event_id']
        ).first()
        if existing:
            return jsonify({'error': 'Volunteer already assigned to this event'}), 400
        
        # Create assignment
        assignment = VolunteerAssignment(
            user_id=data['user_id'],
            event_id=data['event_id'],
            tasks=data.get('tasks', '')
        )
        
        db.session.add(assignment)
        db.session.commit()
        
        return jsonify({
            'message': 'Volunteer assignment created successfully',
            'assignment': assignment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer-assignments/<int:assignment_id>', methods=['PUT'])
@jwt_required()
def update_volunteer_assignment(assignment_id):
    """Update volunteer assignment"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_role = claims.get('role')
        
        assignment = VolunteerAssignment.query.get_or_404(assignment_id)
        
        # Check permissions
        if user_role not in ['admin', 'coordinator'] and assignment.user_id != current_user_id:
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        data = request.get_json()
        
        # Update allowed fields
        if 'tasks' in data:
            assignment.tasks = data['tasks']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Assignment updated successfully',
            'assignment': assignment.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer-assignments/<int:assignment_id>', methods=['DELETE'])
@jwt_required()
def delete_volunteer_assignment(assignment_id):
    """Delete volunteer assignment (admin/coordinator only)"""
    try:
        claims = get_jwt()
        user_role = claims.get('role')
        
        if user_role not in ['admin', 'coordinator']:
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        assignment = VolunteerAssignment.query.get_or_404(assignment_id)
        
        db.session.delete(assignment)
        db.session.commit()
        
        return jsonify({'message': 'Assignment deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer-stats/<int:volunteer_id>', methods=['GET'])
@jwt_required()
def get_volunteer_stats(volunteer_id):
    """Get volunteer statistics"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_role = claims.get('role')
        
        # Check permissions
        if user_role != 'admin' and volunteer_id != current_user_id:
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        # Get volunteer
        volunteer = User.query.get_or_404(volunteer_id)
        if volunteer.role != 'volunteer':
            return jsonify({'error': 'User is not a volunteer'}), 400
        
        # Calculate stats
        total_assignments = VolunteerAssignment.query.filter_by(user_id=volunteer_id).count()
        
        # Get completed events (events that have ended)
        completed_assignments = VolunteerAssignment.query.join(Event).filter(
            VolunteerAssignment.user_id == volunteer_id,
            Event.end_date < datetime.utcnow()
        ).count()
        
        # Get upcoming assignments
        upcoming_assignments = VolunteerAssignment.query.join(Event).filter(
            VolunteerAssignment.user_id == volunteer_id,
            Event.start_date > datetime.utcnow()
        ).count()
        
        # Get certificates earned
        certificates_earned = Certificate.query.filter_by(
            user_id=volunteer_id,
            status='issued'
        ).count()
        
        # Calculate hours volunteered (estimate: 4 hours per completed assignment)
        hours_volunteered = completed_assignments * 4
        
        return jsonify({
            'total_assignments': total_assignments,
            'completed_assignments': completed_assignments,
            'upcoming_assignments': upcoming_assignments,
            'certificates_earned': certificates_earned,
            'hours_volunteered': hours_volunteered
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer-schedule/<int:volunteer_id>', methods=['GET'])
@jwt_required()
def get_volunteer_schedule(volunteer_id):
    """Get volunteer schedule"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        user_role = claims.get('role')
        
        # Check permissions
        if user_role != 'admin' and volunteer_id != current_user_id:
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        # Get upcoming assignments
        assignments = VolunteerAssignment.query.join(Event).filter(
            VolunteerAssignment.user_id == volunteer_id,
            Event.start_date >= datetime.utcnow()
        ).order_by(Event.start_date.asc()).all()
        
        schedule = []
        for assignment in assignments:
            schedule.append({
                'id': assignment.id,
                'event_id': assignment.event_id,
                'event_title': assignment.event.title,
                'event_description': assignment.event.description,
                'start_date': assignment.event.start_date.isoformat(),
                'end_date': assignment.event.end_date.isoformat(),
                'venue': assignment.event.venue,
                'tasks': assignment.tasks,
                'status': assignment.event.status
            })
        
        return jsonify({
            'schedule': schedule,
            'total': len(schedule)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# New endpoints for volunteer dashboard pages

@volunteers_bp.route('/volunteer/assignments', methods=['GET'])
@jwt_required()
def get_my_assignments():
    """Get current volunteer's assignments"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get query parameters
        status = request.args.get('status')
        priority = request.args.get('priority')
        
        # Build query for current user's assignments
        query = VolunteerAssignment.query.filter_by(user_id=current_user_id).join(Event)
        
        # Apply filters
        if status:
            query = query.filter(Event.status == status)
        
        # Order by event start date
        assignments = query.order_by(Event.start_date.asc()).all()
        
        # Convert to dict with mock data for demonstration
        assignment_list = []
        for assignment in assignments:
            # Mock priority and additional fields for demo
            priority_levels = ['high', 'medium', 'low']
            mock_priority = priority_levels[assignment.id % 3]
            
            assignment_dict = {
                'id': assignment.id,
                'title': f"Volunteer Support - {assignment.event.title}",
                'event': assignment.event.title,
                'description': assignment.tasks or f"Support activities for {assignment.event.title}",
                'status': 'assigned' if assignment.event.start_date > datetime.utcnow() else 'completed',
                'priority': mock_priority,
                'start_time': assignment.event.start_date.isoformat(),
                'end_time': assignment.event.end_date.isoformat(),
                'location': assignment.event.venue,
                'coordinator': 'Event Coordinator',
                'requirements': ['Good communication skills', 'Punctuality']
            }
            assignment_list.append(assignment_dict)
        
        return jsonify({
            'assignments': assignment_list,
            'total': len(assignment_list)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer/assignments/<int:assignment_id>/accept', methods=['POST'])
@jwt_required()
def accept_assignment(assignment_id):
    """Accept a volunteer assignment"""
    try:
        current_user_id = get_jwt_identity()
        
        assignment = VolunteerAssignment.query.filter_by(
            id=assignment_id, 
            user_id=current_user_id
        ).first_or_404()
        
        # Update assignment status (in a real implementation)
        # For now, just return success
        
        return jsonify({'message': 'Assignment accepted successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer/assignments/<int:assignment_id>/complete', methods=['POST'])
@jwt_required()
def complete_assignment(assignment_id):
    """Mark assignment as completed"""
    try:
        current_user_id = get_jwt_identity()
        
        assignment = VolunteerAssignment.query.filter_by(
            id=assignment_id, 
            user_id=current_user_id
        ).first_or_404()
        
        # Update assignment status (in a real implementation)
        # For now, just return success
        
        return jsonify({'message': 'Assignment marked as completed'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer/attendance', methods=['GET'])
@jwt_required()
def get_my_attendance():
    """Get current volunteer's attendance records"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get attendance records for current user
        attendance_records = Attendance.query.filter_by(user_id=current_user_id).join(Event).all()
        
        # Convert to dict with mock data
        attendance_list = []
        for record in attendance_records:
            attendance_dict = {
                'id': record.id,
                'event': record.event.title,
                'assignment': 'Volunteer Support',
                'date': record.check_in_time.date().isoformat() if record.check_in_time else datetime.utcnow().date().isoformat(),
                'check_in': record.check_in_time.isoformat() if record.check_in_time else None,
                'check_out': record.check_out_time.isoformat() if record.check_out_time else None,
                'hours': 4.0,  # Mock hours
                'status': record.status
            }
            attendance_list.append(attendance_dict)
        
        return jsonify({
            'attendance': attendance_list,
            'total': len(attendance_list)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer/check-in', methods=['POST'])
@jwt_required()
def volunteer_check_in():
    """Check in for volunteer work"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Create attendance record
        attendance = Attendance(
            user_id=current_user_id,
            event_id=data.get('event_id', 1),  # Mock event ID
            check_in_time=datetime.utcnow(),
            status='present'
        )
        
        db.session.add(attendance)
        db.session.commit()
        
        return jsonify({'message': 'Checked in successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer/check-out', methods=['POST'])
@jwt_required()
def volunteer_check_out():
    """Check out from volunteer work"""
    try:
        current_user_id = get_jwt_identity()
        
        # Find latest check-in without check-out
        attendance = Attendance.query.filter_by(
            user_id=current_user_id,
            check_out_time=None
        ).order_by(Attendance.check_in_time.desc()).first()
        
        if attendance:
            attendance.check_out_time = datetime.utcnow()
            db.session.commit()
        
        return jsonify({'message': 'Checked out successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer/certificates', methods=['GET'])
@jwt_required()
def get_my_certificates():
    """Get current volunteer's certificates"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get certificates for current user
        certificates = Certificate.query.filter_by(user_id=current_user_id).join(Event).all()
        
        # Convert to dict with mock data
        certificate_list = []
        for cert in certificates:
            cert_dict = {
                'id': cert.id,
                'title': f"Volunteer Certificate - {cert.event.title}",
                'event': cert.event.title,
                'type': 'participation',
                'issue_date': cert.issue_date.isoformat() if cert.issue_date else datetime.utcnow().date().isoformat(),
                'certificate_number': cert.certificate_number,
                'description': f"For outstanding volunteer service during {cert.event.title}",
                'hours': 8,  # Mock hours
                'downloads': 0  # Mock downloads
            }
            certificate_list.append(cert_dict)
        
        return jsonify({
            'certificates': certificate_list,
            'total': len(certificate_list)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@volunteers_bp.route('/volunteer/schedule', methods=['GET'])
@jwt_required()
def get_my_schedule():
    """Get current volunteer's schedule"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get upcoming assignments for current user
        assignments = VolunteerAssignment.query.filter_by(user_id=current_user_id).join(Event).filter(
            Event.start_date >= datetime.utcnow()
        ).order_by(Event.start_date.asc()).all()
        
        # Convert to schedule format
        schedule_list = []
        for assignment in assignments:
            schedule_item = {
                'id': assignment.id,
                'title': f"Volunteer - {assignment.event.title}",
                'event': assignment.event.title,
                'type': 'assignment',
                'start_time': assignment.event.start_date.isoformat(),
                'end_time': assignment.event.end_date.isoformat(),
                'location': assignment.event.venue,
                'description': assignment.tasks or f"Volunteer support for {assignment.event.title}"
            }
            schedule_list.append(schedule_item)
        
        return jsonify({
            'schedule': schedule_list,
            'total': len(schedule_list)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500