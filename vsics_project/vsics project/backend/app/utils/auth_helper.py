from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt

def admin_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get('role') == 'admin':
                return fn(*args, **kwargs)
            else:
                return jsonify({'error': 'Admin access required'}), 403
        return decorator
    return wrapper

def coordinator_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get('role') in ['admin', 'coordinator']:
                return fn(*args, **kwargs)
            else:
                return jsonify({'error': 'Coordinator access required'}), 403
        return decorator
    return wrapper

def volunteer_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get('role') in ['admin', 'coordinator', 'volunteer']:
                return fn(*args, **kwargs)
            else:
                return jsonify({'error': 'Volunteer access required'}), 403
        return decorator
    return wrapper