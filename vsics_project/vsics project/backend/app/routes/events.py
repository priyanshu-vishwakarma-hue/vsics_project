from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models.event import Event, Participation, VolunteerAssignment
from app.models.user import User
from datetime import datetime

events_bp = Blueprint('events', __name__)

@events_bp.route('/', methods=['GET'])
def get_events():
    # Get query parameters for filtering
    category = request.args.get('category')
    status = request.args.get('status')
    coordinator_id = request.args.get('coordinator_id')
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Build query
    query = Event.query
    
    if category:
        query = query.filter_by(category=category)
    if status:
        query = query.filter_by(status=status)
    if coordinator_id:
        query = query.filter_by(coordinator_id=coordinator_id)
    if search:
        query = query.filter(Event.title.ilike(f'%{search}%'))
    
    # Paginate results
    pagination = query.order_by(Event.start_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    events = pagination.items
    
    if request.content_type == 'application/json' or request.args.get('format') == 'json':
        return jsonify({
            'events': [event.to_dict() for event in events],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
    else:
        return render_template('events.html', events=events, pagination=pagination)

@events_bp.route('/<int:event_id>', methods=['GET'])
def get_event(event_id):
    event = Event.query.get_or_404(event_id)
    
    if request.content_type == 'application/json':
        return jsonify({
            'event': event.to_dict()
        }), 200
    else:
        # Check if user is registered
        user_id = get_jwt_identity() if request.cookies.get('auth_token') else None
        is_registered = False
        if user_id:
            participation = Participation.query.filter_by(
                user_id=user_id, event_id=event_id
            ).first()
            is_registered = participation is not None
        
        return render_template('event_detail.html', 
                             event=event, 
                             is_registered=is_registered)

@events_bp.route('/', methods=['POST'])
@jwt_required()
def create_event():
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    # Only coordinators and admins can create events
    if claims.get('role') not in ['coordinator', 'admin']:
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_events'))
    
    if request.content_type == 'application/x-www-form-urlencoded':
        data = request.form
    else:
        data = request.get_json()
    
    # Validate required fields
    required_fields = ['title', 'description', 'category', 'start_date', 'end_date', 'venue']
    for field in required_fields:
        if field not in data or not data[field]:
            if request.content_type == 'application/json':
                return jsonify({'error': f'Missing required field: {field}'}), 400
            else:
                flash(f'Missing required field: {field}', 'error')
                return redirect(url_for('events.create_event_form'))
    
    # Create new event
    new_event = Event(
        title=data['title'],
        description=data['description'],
        category=data['category'],
        start_date=datetime.fromisoformat(data['start_date'].replace('Z', '+00:00')) if isinstance(data['start_date'], str) else data['start_date'],
        end_date=datetime.fromisoformat(data['end_date'].replace('Z', '+00:00')) if isinstance(data['end_date'], str) else data['end_date'],
        venue=data['venue'],
        coordinator_id=user_id,
        max_participants=data.get('max_participants', 100)
    )
    
    # If admin, auto-approve
    if claims.get('role') == 'admin':
        new_event.status = 'approved'
    
    db.session.add(new_event)
    db.session.commit()
    
    if request.content_type == 'application/json':
        return jsonify({
            'message': 'Event created successfully',
            'event': new_event.to_dict()
        }), 201
    else:
        flash('Event created successfully', 'success')
        return redirect(url_for('events.get_event', event_id=new_event.id))

@events_bp.route('/<int:event_id>', methods=['PUT'])
@jwt_required()
def update_event(event_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    event = Event.query.get_or_404(event_id)
    
    # Only event coordinator or admin can update
    if event.coordinator_id != user_id and claims.get('role') != 'admin':
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_event', event_id=event_id))
    
    if request.content_type == 'application/x-www-form-urlencoded':
        data = request.form
    else:
        data = request.get_json()
    
    # Update event fields
    if 'title' in data:
        event.title = data['title']
    if 'description' in data:
        event.description = data['description']
    if 'category' in data:
        event.category = data['category']
    if 'start_date' in data:
        event.start_date = datetime.fromisoformat(data['start_date'].replace('Z', '+00:00')) if isinstance(data['start_date'], str) else data['start_date']
    if 'end_date' in data:
        event.end_date = datetime.fromisoformat(data['end_date'].replace('Z', '+00:00')) if isinstance(data['end_date'], str) else data['end_date']
    if 'venue' in data:
        event.venue = data['venue']
    if 'max_participants' in data:
        event.max_participants = data['max_participants']
    if 'status' in data and claims.get('role') == 'admin':
        event.status = data['status']
    
    db.session.commit()
    
    if request.content_type == 'application/json':
        return jsonify({
            'message': 'Event updated successfully',
            'event': event.to_dict()
        }), 200
    else:
        flash('Event updated successfully', 'success')
        return redirect(url_for('events.get_event', event_id=event_id))

@events_bp.route('/<int:event_id>', methods=['DELETE'])
@jwt_required()
def delete_event(event_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    event = Event.query.get_or_404(event_id)
    
    # Only event coordinator or admin can delete
    if event.coordinator_id != user_id and claims.get('role') != 'admin':
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_event', event_id=event_id))
    
    db.session.delete(event)
    db.session.commit()
    
    if request.content_type == 'application/json':
        return jsonify({
            'message': 'Event deleted successfully'
        }), 200
    else:
        flash('Event deleted successfully', 'success')
        return redirect(url_for('events.get_events'))

@events_bp.route('/<int:event_id>/register', methods=['POST'])
@jwt_required()
def register_for_event(event_id):
    user_id = get_jwt_identity()
    
    event = Event.query.get_or_404(event_id)
    
    # Check if event is available for registration
    if event.status != 'approved':
        if request.content_type == 'application/json':
            return jsonify({'error': 'Event is not available for registration'}), 400
        else:
            flash('Event is not available for registration', 'error')
            return redirect(url_for('events.get_event', event_id=event_id))
    
    # Check if user is already registered
    existing_participation = Participation.query.filter_by(
        user_id=user_id, event_id=event_id
    ).first()
    
    if existing_participation:
        if request.content_type == 'application/json':
            return jsonify({'error': 'Already registered for this event'}), 400
        else:
            flash('Already registered for this event', 'error')
            return redirect(url_for('events.get_event', event_id=event_id))
    
    # Check if event has reached maximum participants
    if event.participations.count() >= event.max_participants:
        if request.content_type == 'application/json':
            return jsonify({'error': 'Event has reached maximum participants'}), 400
        else:
            flash('Event has reached maximum participants', 'error')
            return redirect(url_for('events.get_event', event_id=event_id))
    
    # Register user for event
    participation = Participation(
        user_id=user_id,
        event_id=event_id
    )
    
    db.session.add(participation)
    db.session.commit()
    
    if request.content_type == 'application/json':
        return jsonify({
            'message': 'Registered for event successfully',
            'participation': participation.to_dict()
        }), 201
    else:
        flash('Registered for event successfully', 'success')
        return redirect(url_for('events.get_event', event_id=event_id))

@events_bp.route('/create', methods=['GET'])
@jwt_required()
def create_event_form():
    return render_template('create_event.html')


@events_bp.route('/<int:event_id>/approve', methods=['PUT'])
@jwt_required()
def approve_event(event_id):
    claims = get_jwt()
    
    # Only admins can approve events
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    event = Event.query.get_or_404(event_id)
    
    if event.status != 'pending':
        return jsonify({'error': 'Event is not pending approval'}), 400
    
    data = request.get_json() or {}
    
    event.status = 'approved'
    db.session.commit()
    
    return jsonify({
        'message': 'Event approved successfully',
        'event': event.to_dict()
    }), 200


@events_bp.route('/<int:event_id>/reject', methods=['PUT'])
@jwt_required()
def reject_event(event_id):
    claims = get_jwt()
    
    # Only admins can reject events
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    event = Event.query.get_or_404(event_id)
    
    if event.status != 'pending':
        return jsonify({'error': 'Event is not pending approval'}), 400
    
    data = request.get_json() or {}
    reason = data.get('reason', 'No reason provided')
    
    event.status = 'rejected'
    # TODO: Send notification to coordinator with reason
    db.session.commit()
    
    return jsonify({
        'message': 'Event rejected successfully',
        'event': event.to_dict(),
        'reason': reason
    }), 200
