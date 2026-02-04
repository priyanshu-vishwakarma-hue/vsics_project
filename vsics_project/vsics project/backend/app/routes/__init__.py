# This file makes the routes directory a Python package
from .auth import auth_bp
from .events import events_bp
from .attendance import attendance_bp
from .finance import finance_bp
from .certificates import certificates_bp
from .announcements import announcements_bp
from .analytics import analytics_bp
from .media import media_bp

__all__ = [
    'auth_bp',
    'events_bp',
    'attendance_bp',
    'finance_bp',
    'certificates_bp',
    'announcements_bp',
    'analytics_bp',
    'media_bp'
]