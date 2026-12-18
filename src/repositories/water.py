from sqlalchemy import func

from src import db
from src.models.water import WaterEntry
from src.repositories.base import OwnedRepository


class WaterRepository(OwnedRepository):
    model = WaterEntry

    def history(self, user_id):
        return (
            self.for_user(user_id)
            .order_by(WaterEntry.entry_date.desc(), WaterEntry.id.desc())
            .all()
        )

    def on_date(self, user_id, day):
        return (
            self.for_user(user_id)
            .filter_by(entry_date=day)
            .order_by(WaterEntry.created_at.desc())
            .all()
        )

    def daily_totals(self, user_id, start, end):
        rows = (
            db.session.query(WaterEntry.entry_date, func.sum(WaterEntry.amount_ml))
            .filter(
                WaterEntry.user_id == user_id, WaterEntry.entry_date.between(start, end)
            )
            .group_by(WaterEntry.entry_date)
            .all()
        )
        return {day: int(amount) for day, amount in rows}


water_repo = WaterRepository()
