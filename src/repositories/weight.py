from src.models.weight import WeightEntry
from src.repositories.base import OwnedRepository


class WeightRepository(OwnedRepository):
    model = WeightEntry

    def on_date(self, user_id, day):
        return self.for_user(user_id).filter_by(entry_date=day).first()

    def history(self, user_id, newest_first=True):
        day = WeightEntry.entry_date
        return (
            self.for_user(user_id)
            .order_by(day.desc() if newest_first else day.asc())
            .all()
        )


weight_repo = WeightRepository()
