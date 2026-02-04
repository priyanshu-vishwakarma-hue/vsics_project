"""
Authentication and user management validation schemas
"""

from marshmallow import Schema, fields, validate, ValidationError
import re


def validate_password_strength(password):
    """Validate password strength"""
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long")
    
    if not re.search(r'[A-Z]', password):
        raise ValidationError("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        raise ValidationError("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        raise ValidationError("Password must contain at least one digit")


class UserRegistrationSchema(Schema):
    """Schema for user registration validation"""
    username = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=64),
            validate.Regexp(
                r'^[a-zA-Z0-9_-]+$',
                error="Username can only contain letters, numbers, underscores, and hyphens"
            )
        ]
    )
    email = fields.Email(required=True, validate=validate.Length(max=120))
    password = fields.Str(
        required=True, 
        validate=[
            validate.Length(min=8, max=128),
            validate_password_strength
        ]
    )
    first_name = fields.Str(required=True, validate=validate.Length(min=1, max=64))
    last_name = fields.Str(required=True, validate=validate.Length(min=1, max=64))


class UserLoginSchema(Schema):
    """Schema for user login validation"""
    username = fields.Str(required=True, validate=validate.Length(min=1, max=64))
    password = fields.Str(required=True, validate=validate.Length(min=1, max=128))


class PasswordResetRequestSchema(Schema):
    """Schema for password reset request validation"""
    email = fields.Email(required=True, validate=validate.Length(max=120))


class PasswordResetSchema(Schema):
    """Schema for password reset validation"""
    password = fields.Str(
        required=True, 
        validate=[
            validate.Length(min=8, max=128),
            validate_password_strength
        ]
    )


class UserUpdateSchema(Schema):
    """Schema for user profile update validation"""
    first_name = fields.Str(validate=validate.Length(min=1, max=64))
    last_name = fields.Str(validate=validate.Length(min=1, max=64))
    email = fields.Email(validate=validate.Length(max=120))