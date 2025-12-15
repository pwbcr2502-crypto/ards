import re
from datetime import datetime, timedelta
from typing import Dict
from dateutil.relativedelta import relativedelta


def resolve_parameters(sql: str, custom_params: Dict[str, str] = None) -> str:
    """
    Resolve date parameters in SQL query

    Supported parameters:
        ${today} - Current date
        ${yesterday} - Previous day
        ${month_begin} - First day of current month
        ${month_end} - Last day of current month
        ${last_month_begin} - First day of last month
        ${last_month_end} - Last day of last month
        ${yyyyMMdd} - Current date in yyyyMMdd format

    Args:
        sql: SQL query with parameters
        custom_params: Additional custom parameters to resolve

    Returns:
        SQL query with resolved parameters
    """
    now = datetime.now()

    # Define standard date parameters
    params = {
        'today': now.strftime('%Y-%m-%d'),
        'yesterday': (now - timedelta(days=1)).strftime('%Y-%m-%d'),
        'month_begin': now.replace(day=1).strftime('%Y-%m-%d'),
        'month_end': get_month_end(now).strftime('%Y-%m-%d'),
        'last_month_begin': get_last_month_begin(now).strftime('%Y-%m-%d'),
        'last_month_end': get_last_month_end(now).strftime('%Y-%m-%d'),
        'yyyyMMdd': now.strftime('%Y%m%d'),
    }

    # Add custom parameters if provided
    if custom_params:
        params.update(custom_params)

    # Replace parameters in SQL
    result = sql
    for key, value in params.items():
        pattern = r'\$\{' + re.escape(key) + r'\}'
        result = re.sub(pattern, value, result, flags=re.IGNORECASE)

    return result


def get_month_end(date: datetime) -> datetime:
    """Get the last day of the month for a given date"""
    # Go to first day of next month, then subtract one day
    next_month = date.replace(day=28) + timedelta(days=4)
    last_day = next_month.replace(day=1) - timedelta(days=1)
    return last_day


def get_last_month_begin(date: datetime) -> datetime:
    """Get the first day of last month"""
    return (date.replace(day=1) - timedelta(days=1)).replace(day=1)


def get_last_month_end(date: datetime) -> datetime:
    """Get the last day of last month"""
    return date.replace(day=1) - timedelta(days=1)


def extract_parameters(sql: str) -> list:
    """
    Extract all parameter placeholders from SQL query

    Args:
        sql: SQL query

    Returns:
        List of parameter names found in the query
    """
    pattern = r'\$\{(\w+)\}'
    matches = re.findall(pattern, sql)
    return list(set(matches))  # Return unique parameters


def validate_parameters(sql: str, allowed_params: list = None) -> tuple[bool, str]:
    """
    Validate that all parameters in SQL are allowed

    Args:
        sql: SQL query
        allowed_params: List of allowed parameter names. If None, only standard params are allowed.

    Returns:
        Tuple of (is_valid, error_message)
    """
    standard_params = [
        'today', 'yesterday', 'month_begin', 'month_end',
        'last_month_begin', 'last_month_end', 'yyyyMMdd'
    ]

    if allowed_params is None:
        allowed_params = standard_params
    else:
        allowed_params = standard_params + allowed_params

    found_params = extract_parameters(sql)

    for param in found_params:
        if param not in allowed_params:
            return False, f"Unknown parameter: ${{{param}}}"

    return True, ""


# Additional helper functions for advanced date calculations
def get_week_begin(date: datetime = None) -> str:
    """Get Monday of the current week"""
    if date is None:
        date = datetime.now()
    week_begin = date - timedelta(days=date.weekday())
    return week_begin.strftime('%Y-%m-%d')


def get_week_end(date: datetime = None) -> str:
    """Get Sunday of the current week"""
    if date is None:
        date = datetime.now()
    week_end = date + timedelta(days=6 - date.weekday())
    return week_end.strftime('%Y-%m-%d')


def get_quarter_begin(date: datetime = None) -> str:
    """Get first day of current quarter"""
    if date is None:
        date = datetime.now()
    quarter = (date.month - 1) // 3
    quarter_begin = date.replace(month=quarter * 3 + 1, day=1)
    return quarter_begin.strftime('%Y-%m-%d')


def get_year_begin(date: datetime = None) -> str:
    """Get first day of current year"""
    if date is None:
        date = datetime.now()
    return date.replace(month=1, day=1).strftime('%Y-%m-%d')
