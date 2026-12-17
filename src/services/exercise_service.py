
from datetime import timedelta

from src.models.exercise import Exercise
from src.services.time_service import TimeService


def get_weekly_exercise_counts(user_id):
    today = TimeService.get_cairo_date()
    start_date = today - timedelta(days=6)

    entries = Exercise.query.filter(
        Exercise.user_id == user_id,
        Exercise.entry_date >= start_date,
        Exercise.entry_date <= today,
    ).all()

    counts = {start_date + timedelta(days=offset): 0 for offset in range(7)}

    for entry in entries:
        if entry.entry_date in counts:
            counts[entry.entry_date] += 1

    return [
        {"date": day.isoformat(), "count": counts[day]}
        for day in sorted(counts)
    ]
