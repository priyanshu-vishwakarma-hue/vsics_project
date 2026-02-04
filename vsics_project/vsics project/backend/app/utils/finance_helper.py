from app import db
from app.models.finance import Budget

def calculate_budget_utilization(event_id):
    """
    Calculate budget utilization for an event
    Returns a dictionary with budget details
    """
    budgets = Budget.query.filter_by(event_id=event_id).all()
    finances = Finance.query.filter_by(event_id=event_id, status='approved').all()
    
    budget_data = []
    total_allocated = 0
    total_spent = 0
    
    for budget in budgets:
        # Calculate spent amount for this budget category
        spent = sum(
            f.amount for f in finances 
            if f.type == 'expense' and f.category == budget.category
        )
        
        utilization = (spent / budget.allocated_amount * 100) if budget.allocated_amount > 0 else 0
        
        budget_data.append({
            'category': budget.category,
            'allocated': budget.allocated_amount,
            'spent': spent,
            'remaining': budget.allocated_amount - spent,
            'utilization': utilization
        })
        
        total_allocated += budget.allocated_amount
        total_spent += spent
    
    total_utilization = (total_spent / total_allocated * 100) if total_allocated > 0 else 0
    
    return {
        'budgets': budget_data,
        'totals': {
            'allocated': total_allocated,
            'spent': total_spent,
            'remaining': total_allocated - total_spent,
            'utilization': total_utilization
        }
    }

def check_budget_availability(event_id, category, amount):
    """
    Check if there's enough budget for an expense in a specific category
    Returns True if budget is available, False otherwise
    """
    budget = Budget.query.filter_by(event_id=event_id, category=category).first()
    
    if not budget:
        return False
    
    # Calculate already spent amount
    spent = sum(
        f.amount for f in Finance.query.filter_by(
            event_id=event_id, 
            category=category, 
            status='approved',
            type='expense'
        ).all()
    )
    
    return (budget.allocated_amount - spent) >= amount

def create_budget_alert(event_id, category, severity="warning"):
    """
    Create a budget alert when utilization is high
    """
    budget_data = calculate_budget_utilization(event_id)
    
    for budget in budget_data['budgets']:
        if budget['category'] == category and budget['utilization'] > 80:
            # In a real implementation, this would send an email or notification
            print(f"Budget alert for {category}: {budget['utilization']}% utilized")
            return {
                'alert': True,
                'category': category,
                'utilization': budget['utilization'],
                'severity': 'critical' if budget['utilization'] > 90 else 'warning'
            }
    
    return {'alert': False}