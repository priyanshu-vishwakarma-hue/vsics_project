"""
Input validation utilities
"""

from functools import wraps
from flask import request, jsonify
from marshmallow import ValidationError
import bleach


def validate_json(schema_class):
    """
    Decorator to validate JSON input against a marshmallow schema
    Only validates POST, PUT, PATCH requests
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Only validate for methods that have request bodies
            if request.method in ['POST', 'PUT', 'PATCH']:
                try:
                    # Get JSON data from request
                    if request.content_type == 'application/json':
                        data = request.get_json()
                    else:
                        data = request.form.to_dict()
                    
                    if not data:
                        return jsonify({'error': 'No input data provided'}), 400
                    
                    # Validate data against schema
                    schema = schema_class()
                    validated_data = schema.load(data)
                    
                    # Add validated data to request context
                    request.validated_data = validated_data
                    
                except ValidationError as err:
                    return jsonify({
                        'error': 'Validation failed',
                        'details': err.messages
                    }), 400
                except Exception as err:
                    return jsonify({
                        'error': 'Invalid request data',
                        'details': str(err)
                    }), 400
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def sanitize_html(content, allowed_tags=None, allowed_attributes=None):
    """
    Sanitize HTML content to prevent XSS attacks
    """
    if allowed_tags is None:
        allowed_tags = [
            'p', 'br', 'strong', 'em', 'u', 'ol', 'ul', 'li',
            'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote'
        ]
    
    if allowed_attributes is None:
        allowed_attributes = {
            '*': ['class'],
            'a': ['href', 'title'],
            'img': ['src', 'alt', 'width', 'height']
        }
    
    return bleach.clean(
        content,
        tags=allowed_tags,
        attributes=allowed_attributes,
        strip=True
    )


def validate_file_upload(file, allowed_extensions=None, max_size=None):
    """
    Validate file upload
    """
    if not file or file.filename == '':
        return False, "No file selected"
    
    if allowed_extensions:
        file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if file_ext not in allowed_extensions:
            return False, f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"
    
    if max_size and hasattr(file, 'content_length') and file.content_length > max_size:
        return False, f"File size exceeds maximum allowed size of {max_size} bytes"
    
    return True, "File is valid"


def validate_pagination_params(page=1, per_page=20, max_per_page=100):
    """
    Validate pagination parameters
    """
    try:
        page = int(page) if page else 1
        per_page = int(per_page) if per_page else 20
        
        if page < 1:
            page = 1
        
        if per_page < 1:
            per_page = 20
        elif per_page > max_per_page:
            per_page = max_per_page
        
        return page, per_page
    except (ValueError, TypeError):
        return 1, 20