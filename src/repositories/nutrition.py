from src.models.nutrition import MealEntry, SavedFood
from src.repositories.base import OwnedRepository


class MealRepository(OwnedRepository):
    model = MealEntry

    def history(self, user_id, start=None, end=None):
        query = self.for_user(user_id)
        if start is not None:
            query = query.filter(MealEntry.date_time >= start)
        if end is not None:
            query = query.filter(MealEntry.date_time < end)
        return query.order_by(
            MealEntry.date_time.desc(), MealEntry.meal_id.desc()
        ).all()


class FoodRepository(OwnedRepository):
    model = SavedFood

    def list_for(self, user_id, search=""):
        query = self.for_user(user_id)
        if search:
            query = query.filter(SavedFood.name.icontains(search, autoescape=True))
        return query.order_by(SavedFood.name, SavedFood.food_id).all()


meal_repo = MealRepository()
food_repo = FoodRepository()
