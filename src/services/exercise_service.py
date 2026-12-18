from datetime import timedelta

from src.repositories.exercise import exercise_repo
from src.services.time_service import TimeService


def get_weekly_exercise_counts(user_id):
    today = TimeService.get_cairo_date()
    start_date = today - timedelta(days=6)

    entries = exercise_repo.between(user_id, start_date, today)

    counts = {start_date + timedelta(days=offset): 0 for offset in range(7)}

    for entry in entries:
        if entry.entry_date in counts:
            counts[entry.entry_date] += 1

    return [{"date": day.isoformat(), "count": counts[day]} for day in sorted(counts)]
