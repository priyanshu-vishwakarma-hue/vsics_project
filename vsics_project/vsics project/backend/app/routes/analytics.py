from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func, extract, and_, or_
from datetime import datetime, date, timedelta
from app import db
from app.models.event import Event, Participation
from app.models.user import User
from app.models.attendance import Attendance
from app.models.finance import Finance
from app.models.certificate import Certificate
from app.models.announcement import Announcement

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/events', methods=['GET'])
@jwt_required()
def get_events_analytics():
    """Get event analytics data"""
    claims = get_jwt()
    
    # Only admins can view analytics
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Get date range parameters
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    
    # Build base query
    query = Event.query
    
    # Apply date filters if provided
    if date_from:
        try:
            date_from_obj = datetime.fromisoformat(date_from)
            query = query.filter(Event.start_date >= date_from_obj)
        except ValueError:
            return jsonify({'error': 'Invalid date_from format'}), 400
    
    if date_to:
        try:
            date_to_obj = datetime.fromisoformat(date_to)
            query = query.filter(Event.start_date <= date_to_obj)
        except ValueError:
            return jsonify({'error': 'Invalid date_to format'}), 400
    
    # Events by category
    category_stats = db.session.query(
        Event.category,
        func.count(Event.id).label('count')
    ).group_by(Event.category).all()
    
    # Events by status
    status_stats = db.session.query(
        Event.status,
        func.count(Event.id).label('count')
    ).group_by(Event.status).all()
    
    # Monthly trends (last 12 months)
    monthly_trends = []
    current_date = datetime.now()
    
    for i in range(12):
        month_start = current_date.replace(day=1) - timedelta(days=30*i)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        month_events = Event.query.filter(
            and_(
                Event.start_date >= month_start,
                Event.start_date <= month_end
            )
        ).count()
        
        monthly_trends.append({
            'month': month_start.strftime('%Y-%m'),
            'month_name': month_start.strftime('%B %Y'),
            'events_count': month_events
        })
    
    # Reverse to get chronological order
    monthly_trends.reverse()
    
    # Participation rates by event
    participation_rates = []
    events_with_participants = db.session.query(
        Event.id,
        Event.title,
        Event.max_participants,
        func.count(Participation.id).label('registered_count')
    ).outerjoin(Participation).group_by(Event.id, Event.title, Event.max_participants).limit(10).all()
    
    for event_id, title, max_participants, registered_count in events_with_participants:
        if max_participants and max_participants > 0:
            participation_rate = (registered_count / max_participants) * 100
        else:
            participation_rate = 0
        
        participation_rates.append({
            'event_id': event_id,
            'event_title': title,
            'max_participants': max_participants or 0,
            'registered_count': registered_count,
            'participation_rate': round(participation_rate, 2)
        })
    
    # Total counts
    total_events = Event.query.count()
    upcoming_events = Event.query.filter(Event.start_date > datetime.now()).count()
    completed_events = Event.query.filter(Event.status == 'completed').count()
    
    return jsonify({
        'total_events': total_events,
        'upcoming_events': upcoming_events,
        'completed_events': completed_events,
        'by_category': [{'category': cat, 'count': count} for cat, count in category_stats],
        'by_status': [{'status': status, 'count': count} for status, count in status_stats],
        'monthly_trends': monthly_trends,
        'participation_rates': participation_rates
    }), 200

@analytics_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users_analytics():
    """Get user analytics data"""
    claims = get_jwt()
    
    # Only admins can view analytics
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Users by role
    role_stats = db.session.query(
        User.role,
        func.count(User.id).label('count')
    ).group_by(User.role).all()
    
    # User growth (last 12 months)
    user_growth = []
    current_date = datetime.now()
    
    for i in range(12):
        month_start = current_date.replace(day=1) - timedelta(days=30*i)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        new_users = User.query.filter(
            and_(
                User.created_at >= month_start,
                User.created_at <= month_end
            )
        ).count()
        
        total_users = User.query.filter(User.created_at <= month_end).count()
        
        user_growth.append({
            'month': month_start.strftime('%Y-%m'),
            'month_name': month_start.strftime('%B %Y'),
            'new_users': new_users,
            'total_users': total_users
        })
    
    # Reverse to get chronological order
    user_growth.reverse()
    
    # Active users (users who participated in events in last 30 days)
    thirty_days_ago = datetime.now() - timedelta(days=30)
    active_users = db.session.query(func.count(func.distinct(Participation.user_id))).filter(
        Participation.registered_at >= thirty_days_ago
    ).scalar() or 0
    
    # Total counts
    total_users = User.query.count()
    active_percentage = (active_users / total_users * 100) if total_users > 0 else 0
    
    return jsonify({
        'total_users': total_users,
        'active_users': active_users,
        'active_percentage': round(active_percentage, 2),
        'by_role': [{'role': role, 'count': count} for role, count in role_stats],
        'user_growth': user_growth
    }), 200

@analytics_bp.route('/attendance', methods=['GET'])
@jwt_required()
def get_attendance_analytics():
    """Get attendance analytics data"""
    claims = get_jwt()
    
    # Only admins can view analytics
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Overall attendance stats
    total_registrations = Participation.query.count()
    attended_count = Attendance.query.filter_by(status='present').count()
    absent_count = Attendance.query.filter_by(status='absent').count()
    late_count = Attendance.query.filter_by(status='late').count()
    
    # Attendance rate by event
    attendance_by_event = []
    events_with_attendance = db.session.query(
        Event.id,
        Event.title,
        func.count(Participation.id).label('registered'),
        func.count(Attendance.id).label('attended')
    ).outerjoin(Participation).outerjoin(Attendance).group_by(Event.id, Event.title).limit(10).all()
    
    for event_id, title, registered, attended in events_with_attendance:
        attendance_rate = (attended / registered * 100) if registered > 0 else 0
        attendance_by_event.append({
            'event_id': event_id,
            'event_title': title,
            'registered': registered,
            'attended': attended,
            'attendance_rate': round(attendance_rate, 2)
        })
    
    # Monthly attendance trends
    monthly_attendance = []
    current_date = datetime.now()
    
    for i in range(6):  # Last 6 months
        month_start = current_date.replace(day=1) - timedelta(days=30*i)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        month_attended = Attendance.query.filter(
            and_(
                Attendance.check_in >= month_start,
                Attendance.check_in <= month_end,
                Attendance.status == 'present'
            )
        ).count()
        
        month_registered = Participation.query.filter(
            and_(
                Participation.registered_at >= month_start,
                Participation.registered_at <= month_end
            )
        ).count()
        
        attendance_rate = (month_attended / month_registered * 100) if month_registered > 0 else 0
        
        monthly_attendance.append({
            'month': month_start.strftime('%Y-%m'),
            'month_name': month_start.strftime('%B %Y'),
            'registered': month_registered,
            'attended': month_attended,
            'attendance_rate': round(attendance_rate, 2)
        })
    
    # Reverse to get chronological order
    monthly_attendance.reverse()
    
    # Overall attendance rate
    overall_attendance_rate = (attended_count / total_registrations * 100) if total_registrations > 0 else 0
    
    return jsonify({
        'total_registrations': total_registrations,
        'attended_count': attended_count,
        'absent_count': absent_count,
        'late_count': late_count,
        'overall_attendance_rate': round(overall_attendance_rate, 2),
        'attendance_by_event': attendance_by_event,
        'monthly_attendance': monthly_attendance
    }), 200

@analytics_bp.route('/finance', methods=['GET'])
@jwt_required()
def get_finance_analytics():
    """Get financial analytics data"""
    claims = get_jwt()
    
    # Only admins can view analytics
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Overall financial stats
    total_revenue = db.session.query(func.sum(Finance.amount)).filter(
        Finance.type == 'income',
        Finance.status == 'approved'
    ).scalar() or 0
    
    total_expenses = db.session.query(func.sum(Finance.amount)).filter(
        Finance.type == 'expense',
        Finance.status == 'approved'
    ).scalar() or 0
    
    net_profit = total_revenue - total_expenses
    
    # Revenue by category
    revenue_by_category = db.session.query(
        Finance.category,
        func.sum(Finance.amount).label('total')
    ).filter(
        Finance.type == 'income',
        Finance.status == 'approved'
    ).group_by(Finance.category).all()
    
    # Expenses by category
    expenses_by_category = db.session.query(
        Finance.category,
        func.sum(Finance.amount).label('total')
    ).filter(
        Finance.type == 'expense',
        Finance.status == 'approved'
    ).group_by(Finance.category).all()
    
    # Monthly financial trends (last 12 months)
    monthly_finance = []
    current_year = datetime.now().year
    
    for month in range(1, 13):
        month_revenue = db.session.query(func.sum(Finance.amount)).filter(
            Finance.type == 'income',
            Finance.status == 'approved',
            extract('year', Finance.transaction_date) == current_year,
            extract('month', Finance.transaction_date) == month
        ).scalar() or 0
        
        month_expenses = db.session.query(func.sum(Finance.amount)).filter(
            Finance.type == 'expense',
            Finance.status == 'approved',
            extract('year', Finance.transaction_date) == current_year,
            extract('month', Finance.transaction_date) == month
        ).scalar() or 0
        
        month_profit = month_revenue - month_expenses
        
        monthly_finance.append({
            'month': month,
            'month_name': datetime(current_year, month, 1).strftime('%B'),
            'revenue': float(month_revenue),
            'expenses': float(month_expenses),
            'profit': float(month_profit)
        })
    
    # Top revenue events
    top_revenue_events = db.session.query(
        Event.id,
        Event.title,
        func.sum(Finance.amount).label('revenue')
    ).join(Finance).filter(
        Finance.type == 'income',
        Finance.status == 'approved'
    ).group_by(Event.id, Event.title).order_by(func.sum(Finance.amount).desc()).limit(5).all()
    
    return jsonify({
        'total_revenue': float(total_revenue),
        'total_expenses': float(total_expenses),
        'net_profit': float(net_profit),
        'profit_margin': round((net_profit / total_revenue * 100), 2) if total_revenue > 0 else 0,
        'revenue_by_category': [{'category': cat, 'total': float(total)} for cat, total in revenue_by_category],
        'expenses_by_category': [{'category': cat, 'total': float(total)} for cat, total in expenses_by_category],
        'monthly_trends': monthly_finance,
        'top_revenue_events': [{'event_id': eid, 'event_title': title, 'revenue': float(revenue)} for eid, title, revenue in top_revenue_events]
    }), 200

@analytics_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_analytics():
    """Get overall dashboard analytics summary"""
    claims = get_jwt()
    
    # Only admins can view analytics
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Key metrics
    total_events = Event.query.count()
    total_users = User.query.count()
    total_certificates = Certificate.query.count()
    active_announcements = Announcement.query.filter_by(is_active=True).count()
    
    # Recent activity (last 7 days)
    seven_days_ago = datetime.now() - timedelta(days=7)
    
    recent_events = Event.query.filter(Event.created_at >= seven_days_ago).count()
    recent_users = User.query.filter(User.created_at >= seven_days_ago).count()
    recent_registrations = Participation.query.filter(Participation.registered_at >= seven_days_ago).count()
    
    # Upcoming events (next 30 days)
    thirty_days_from_now = datetime.now() + timedelta(days=30)
    upcoming_events = Event.query.filter(
        and_(
            Event.start_date >= datetime.now(),
            Event.start_date <= thirty_days_from_now
        )
    ).count()
    
    return jsonify({
        'key_metrics': {
            'total_events': total_events,
            'total_users': total_users,
            'total_certificates': total_certificates,
            'active_announcements': active_announcements,
            'upcoming_events': upcoming_events
        },
        'recent_activity': {
            'new_events': recent_events,
            'new_users': recent_users,
            'new_registrations': recent_registrations
        }
    }), 200