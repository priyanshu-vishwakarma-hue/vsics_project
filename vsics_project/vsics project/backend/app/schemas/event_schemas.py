"""
Event management validation schemas
"""

from marshmallow import Schema, fields, validate, validates, ValidationError
from datetime import datetime


class EventCreateSchema(Schema):
    """Schema for event creation validation"""
    title = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=200)
    )
    description = fields.Str(
        required=True,
        validate=validate.Length(min=10, max=5000)
    )
    category = fields.Str(
        required=True,
        validate=validate.OneOf(['Cultural', 'Sports', 'Technical', 'Academic', 'Social'])
    )
    start_date = fields.DateTime(required=True, format='iso')
    end_date = fields.DateTime(required=True, format='iso')
    venue = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=200)
    )
    max_participants = fields.Int(
        validate=validate.Range(min=1, max=10000),
        missing=100
    )
    
    @validates('start_date')
    def validate_start_date(self, value):
        """Validate that start date is in the future"""
        if value <= datetime.utcnow():
            raise ValidationError("Start date must be in the future")
    
    @validates('end_date')
    def validate_end_date(self, value):
        """Validate that end date is after start date"""
        # This will be validated in validates_schema since we need both dates
        pass
    
    def validates_schema(self, data, **kwargs):
        """Cross-field validation"""
        if 'start_date' in data and 'end_date' in data:
            if data['end_date'] <= data['start_date']:
                raise ValidationError("End date must be after start date")


class EventUpdateSchema(Schema):
    """Schema for event update validation"""
    title = fields.Str(validate=validate.Length(min=1, max=200))
    description = fields.Str(validate=validate.Length(min=10, max=5000))
    category = fields.Str(
        validate=validate.OneOf(['Cultural', 'Sports', 'Technical', 'Academic', 'Social'])
    )
    start_date = fields.DateTime(format='iso')
    end_date = fields.DateTime(format='iso')
    venue = fields.Str(validate=validate.Length(min=1, max=200))
    max_participants = fields.Int(validate=validate.Range(min=1, max=10000))
    status = fields.Str(
        validate=validate.OneOf(['pending', 'approved', 'rejected', 'cancelled', 'completed'])
    )


class EventFilterSchema(Schema):
    """Schema for event filtering validation"""
    category = fields.Str(
        validate=validate.OneOf(['Cultural', 'Sports', 'Technical', 'Academic', 'Social'])
    )
    status = fields.Str(
        validate=validate.OneOf(['pending', 'approved', 'rejected', 'cancelled', 'completed'])
    )
    coordinator_id = fields.Int(validate=validate.Range(min=1))
    start_date_from = fields.DateTime(format='iso')
    start_date_to = fields.DateTime(format='iso')
    page = fields.Int(validate=validate.Range(min=1), missing=1)
    per_page = fields.Int(validate=validate.Range(min=1, max=100), missing=20)