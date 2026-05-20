from datetime import datetime
from functools import wraps
from flask import jsonify
import logging

logger = logging.getLogger(__name__)

def parse_datetime(value):
    """Парсит строку datetime в объект Python datetime."""
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    formats = [
        '%Y-%m-%dT%H:%M',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%Y-%m-%d'
    ]
    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    logger.warning(f"Could not parse datetime: {value}")
    return None


def parse_date(value):
    """Парсит строку даты в объект Python date."""
    if not value:
        return None
    from datetime import date as date_module
    if isinstance(value, date_module):
        return value
    # Try common date formats
    formats = ['%Y-%m-%d', '%d.%m.%Y', '%m/%d/%Y', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M']
    for fmt in formats:
        try:
            dt = datetime.strptime(value, fmt)
            return dt.date()
        except ValueError:
            continue
    logger.warning(f"Could not parse date: {value}")
    return None


def json_response(f):
    """Декоратор для обработки ошибок и возврата JSON."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error in {f.__name__}: {str(e)}")
            return jsonify({'error': str(e)}), 500
    return decorated_function
