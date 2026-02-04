from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func, extract
from datetime import datetime
from app import db
from app.models.finance import Finance, Budget, Sponsorship
from app.models.event import Event

finance_bp = Blueprint('finance', __name__)

@finance_bp.route('/', methods=['GET'])
@jwt_required()
def list_finances():
    """List all financial transactions with filtering"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    user_role = claims.get('role')
    
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    transaction_type = request.args.get('type')  # income or expense
    event_id = request.args.get('event_id', type=int)
    status = request.args.get('status')  # pending, approved, rejected
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    format_type = request.args.get('format', 'json')
    
    # Build query
    query = Finance.query.join(Event)
    
    # Apply role-based filtering
    if user_role == 'admin':
        # Admins can see all finances
        pass
    elif user_role == 'coordinator':
        # Coordinators can only see finances for their events
        query = query.filter(Event.coordinator_id == user_id)
    else:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Apply filters
    if transaction_type:
        query = query.filter(Finance.type == transaction_type)
    if event_id:
        query = query.filter(Finance.event_id == event_id)
    if status:
        query = query.filter(Finance.status == status)
    if date_from:
        try:
            date_from_obj = datetime.fromisoformat(date_from)
            query = query.filter(Finance.transaction_date >= date_from_obj)
        except ValueError:
            return jsonify({'error': 'Invalid date_from format'}), 400
    if date_to:
        try:
            date_to_obj = datetime.fromisoformat(date_to)
            query = query.filter(Finance.transaction_date <= date_to_obj)
        except ValueError:
            return jsonify({'error': 'Invalid date_to format'}), 400
    
    # Order by date descending
    query = query.order_by(Finance.transaction_date.desc())
    
    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    finances = pagination.items
    
    if format_type == 'json':
        return jsonify({
            'finances': [finance.to_dict() for finance in finances],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        }), 200
    else:
        return render_template('finance_list.html',
                             finances=finances,
                             pagination=pagination)

@finance_bp.route('/<int:finance_id>', methods=['PUT'])
@jwt_required()
def update_finance(finance_id):
    """Update a financial transaction"""
    claims = get_jwt()
    
    # Only admins can update finances
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    finance = Finance.query.get_or_404(finance_id)
    data = request.get_json()
    
    # Update fields if provided
    if 'category' in data:
        finance.category = data['category']
    if 'amount' in data:
        finance.amount = float(data['amount'])
    if 'description' in data:
        finance.description = data['description']
    if 'transaction_date' in data:
        try:
            finance.transaction_date = datetime.fromisoformat(data['transaction_date'])
        except ValueError:
            return jsonify({'error': 'Invalid transaction_date format'}), 400
    if 'status' in data:
        if data['status'] not in ['pending', 'approved', 'rejected']:
            return jsonify({'error': 'Invalid status'}), 400
        finance.status = data['status']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Finance updated successfully',
        'finance': finance.to_dict()
    }), 200

@finance_bp.route('/<int:finance_id>', methods=['DELETE'])
@jwt_required()
def delete_finance(finance_id):
    """Delete a financial transaction"""
    claims = get_jwt()
    
    # Only admins can delete finances
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    finance = Finance.query.get_or_404(finance_id)
    
    db.session.delete(finance)
    db.session.commit()
    
    return jsonify({
        'message': 'Finance deleted successfully'
    }), 200

@finance_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_finance_stats():
    """Get financial statistics"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    user_role = claims.get('role')
    
    # Build base query
    base_query = Finance.query.join(Event)
    
    # Apply role-based filtering
    if user_role == 'admin':
        # Admins can see all finances
        pass
    elif user_role == 'coordinator':
        # Coordinators can only see finances for their events
        base_query = base_query.filter(Event.coordinator_id == user_id)
    else:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Calculate totals
    total_revenue = base_query.filter(
        Finance.type == 'income',
        Finance.status == 'approved'
    ).with_entities(func.sum(Finance.amount)).scalar() or 0
    
    total_expenses = base_query.filter(
        Finance.type == 'expense',
        Finance.status == 'approved'
    ).with_entities(func.sum(Finance.amount)).scalar() or 0
    
    net_profit = total_revenue - total_expenses
    
    # Get pending transactions count
    pending_count = base_query.filter(Finance.status == 'pending').count()
    
    # Get monthly trends (last 12 months)
    monthly_trends = []
    current_year = datetime.now().year
    
    for month in range(1, 13):
        month_revenue = base_query.filter(
            Finance.type == 'income',
            Finance.status == 'approved',
            extract('year', Finance.transaction_date) == current_year,
            extract('month', Finance.transaction_date) == month
        ).with_entities(func.sum(Finance.amount)).scalar() or 0
        
        month_expenses = base_query.filter(
            Finance.type == 'expense',
            Finance.status == 'approved',
            extract('year', Finance.transaction_date) == current_year,
            extract('month', Finance.transaction_date) == month
        ).with_entities(func.sum(Finance.amount)).scalar() or 0
        
        monthly_trends.append({
            'month': month,
            'revenue': float(month_revenue),
            'expenses': float(month_expenses),
            'profit': float(month_revenue - month_expenses)
        })
    
    # Get category breakdown
    expense_categories = base_query.filter(
        Finance.type == 'expense',
        Finance.status == 'approved'
    ).with_entities(
        Finance.category,
        func.sum(Finance.amount).label('total')
    ).group_by(Finance.category).all()
    
    income_categories = base_query.filter(
        Finance.type == 'income',
        Finance.status == 'approved'
    ).with_entities(
        Finance.category,
        func.sum(Finance.amount).label('total')
    ).group_by(Finance.category).all()
    
    return jsonify({
        'total_revenue': float(total_revenue),
        'total_expenses': float(total_expenses),
        'net_profit': float(net_profit),
        'pending_count': pending_count,
        'monthly_trends': monthly_trends,
        'expense_by_category': [{'category': cat, 'total': float(total)} for cat, total in expense_categories],
        'income_by_category': [{'category': cat, 'total': float(total)} for cat, total in income_categories]
    }), 200

@finance_bp.route('/', methods=['POST'])
@jwt_required()
def create_finance():
    """Create a new financial transaction"""
    user_id = get_jwt_identity()
    claims = get_jwt()
    user_role = claims.get('role')
    
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['event_id', 'type', 'category', 'amount', 'description']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Validate type
    if data['type'] not in ['income', 'expense']:
        return jsonify({'error': 'Type must be income or expense'}), 400
    
    # Validate event exists
    event = Event.query.get(data['event_id'])
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    # Check permissions
    if user_role == 'admin':
        # Admins can create finances for any event
        pass
    elif user_role == 'coordinator':
        # Coordinators can only create finances for their events
        if event.coordinator_id != user_id:
            return jsonify({'error': 'Insufficient permissions'}), 403
    else:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    # Create new transaction
    finance = Finance(
        event_id=data['event_id'],
        type=data['type'],
        category=data['category'],
        amount=float(data['amount']),
        description=data['description'],
        status='approved' if user_role == 'admin' else 'pending',  # Auto-approve for admin, pending for coordinator
        created_by=user_id  # Set the created_by field
    )
    
    # Set transaction date if provided
    if 'transaction_date' in data:
        try:
            finance.transaction_date = datetime.fromisoformat(data['transaction_date'])
        except ValueError:
            return jsonify({'error': 'Invalid transaction_date format'}), 400
    
    db.session.add(finance)
    db.session.commit()
    
    return jsonify({
        'message': 'Transaction created successfully',
        'finance': finance.to_dict()
    }), 201

@finance_bp.route('/event/<int:event_id>', methods=['GET'])
@jwt_required()
def get_event_finances(event_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    event = Event.query.get_or_404(event_id)
    
    # Check permissions - only event coordinator or admin can view finances
    if event.coordinator_id != user_id and claims.get('role') != 'admin':
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_events'))
    
    finances = Finance.query.filter_by(event_id=event_id).all()
    budgets = Budget.query.filter_by(event_id=event_id).all()
    sponsorships = Sponsorship.query.filter_by(event_id=event_id).all()
    
    # Calculate totals
    total_income = sum(f.amount for f in finances if f.type == 'income' and f.status == 'approved')
    total_expense = sum(f.amount for f in finances if f.type == 'expense' and f.status == 'approved')
    total_budget = sum(b.allocated_amount for b in budgets)
    total_sponsorship = sum(s.amount for s in sponsorships if s.status == 'confirmed')
    
    if request.content_type == 'application/json':
        return jsonify({
            'finances': [finance.to_dict() for finance in finances],
            'budgets': [budget.to_dict() for budget in budgets],
            'sponsorships': [sponsorship.to_dict() for sponsorship in sponsorships],
            'totals': {
                'income': total_income,
                'expense': total_expense,
                'balance': total_income - total_expense,
                'budget': total_budget,
                'sponsorship': total_sponsorship
            }
        }), 200
    else:
        return render_template('event_finances.html',
                             event=event,
                             finances=finances,
                             budgets=budgets,
                             sponsorships=sponsorships,
                             totals={
                                 'income': total_income,
                                 'expense': total_expense,
                                 'balance': total_income - total_expense,
                                 'budget': total_budget,
                                 'sponsorship': total_sponsorship
                             })

@finance_bp.route('/approve/<int:finance_id>', methods=['POST'])
@jwt_required()
def approve_finance(finance_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    # Only admins can approve finances
    if claims.get('role') != 'admin':
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_events'))
    
    finance = Finance.query.get_or_404(finance_id)
    finance.status = 'approved'
    
    db.session.commit()
    
    if request.content_type == 'application/json':
        return jsonify({
            'message': 'Finance approved successfully',
            'finance': finance.to_dict()
        }), 200
    else:
        flash('Finance approved successfully', 'success')
        return redirect(url_for('finance.get_event_finances', event_id=finance.event_id))

@finance_bp.route('/reject/<int:finance_id>', methods=['POST'])
@jwt_required()
def reject_finance(finance_id):
    user_id = get_jwt_identity()
    claims = get_jwt()
    
    # Only admins can reject finances
    if claims.get('role') != 'admin':
        if request.content_type == 'application/json':
            return jsonify({'error': 'Insufficient permissions'}), 403
        else:
            flash('Insufficient permissions', 'error')
            return redirect(url_for('events.get_events'))
    
    finance = Finance.query.get_or_404(finance_id)
    finance.status = 'rejected'
    
    db.session.commit()
    
    if request.content_type == 'application/json':
        return jsonify({
            'message': 'Finance rejected successfully',
            'finance': finance.to_dict()
        }), 200
    else:
        flash('Finance rejected successfully', 'success')
        return redirect(url_for('finance.get_event_finances', event_id=finance.event_id))