"""Cron expression utilities for schedule management."""
from typing import List, Optional, Tuple
from datetime import datetime


def validate_cron_expression(cron: str) -> Tuple[bool, Optional[str]]:
    """Validate cron expression syntax.

    Returns (is_valid, error_message)
    """
    try:
        from croniter import croniter
        croniter(cron)
        return True, None
    except Exception as e:
        return False, str(e)


def get_next_run_times(cron: str, count: int = 5) -> List[datetime]:
    """Get next N run times for a cron expression."""
    try:
        from croniter import croniter
        cron_iter = croniter(cron, datetime.now())
        return [cron_iter.get_next(datetime) for _ in range(count)]
    except Exception:
        return []


def generate_cron_expression(
    schedule_type: str,
    times: List[str],
    days_of_week: Optional[List[int]] = None,
    days_of_month: Optional[List[int]] = None
) -> str:
    """Generate cron expression from schedule configuration.

    Args:
        schedule_type: 'daily', 'weekly', 'monthly'
        times: List of "HH:mm" time strings (max 5)
        days_of_week: List of weekday numbers (0=Sun, 1=Mon, ..., 6=Sat)
        days_of_month: List of day numbers (1-31)

    Returns:
        Standard 5-field cron expression
    """
    if not times:
        raise ValueError("At least one time is required")

    # Parse times to get hours and minutes
    hours = set()
    minutes = set()
    for time_str in times[:5]:  # Max 5 times
        parts = time_str.split(':')
        if len(parts) != 2:
            raise ValueError(f"Invalid time format: {time_str}")
        hours.add(int(parts[0]))
        minutes.add(int(parts[1]))

    # Build minute and hour fields
    minute_field = ','.join(str(m) for m in sorted(minutes))
    hour_field = ','.join(str(h) for h in sorted(hours))

    if schedule_type == 'daily':
        return f"{minute_field} {hour_field} * * *"

    elif schedule_type == 'weekly':
        if not days_of_week:
            days_of_week = [1]  # Default to Monday
        dow_field = ','.join(str(d) for d in sorted(days_of_week))
        return f"{minute_field} {hour_field} * * {dow_field}"

    elif schedule_type == 'monthly':
        if not days_of_month:
            days_of_month = [1]  # Default to 1st
        dom_field = ','.join(str(d) for d in sorted(days_of_month))
        return f"{minute_field} {hour_field} {dom_field} * *"

    else:
        raise ValueError(f"Unsupported schedule type: {schedule_type}")
