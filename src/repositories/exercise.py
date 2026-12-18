from src.models.exercise import Exercise
from src.repositories.base import OwnedRepository


class ExerciseRepository(OwnedRepository):
    model = Exercise

    def history(self, user_id, activity_type=""):
        query = self.for_user(user_id)
        if activity_type:
            query = query.filter_by(activity_type=activity_type)
        return query.order_by(
            Exercise.entry_date.desc(), Exercise.created_at.desc()
        ).all()

    def between(self, user_id, start, end):
        return (
            self.for_user(user_id).filter(Exercise.entry_date.between(start, end)).all()
        )


exercise_repo = ExerciseRepository()
