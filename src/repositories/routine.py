from src.models.routine import Routine
from src.repositories.base import OwnedRepository


class RoutineRepository(OwnedRepository):
    model = Routine

    def list_for(self, user_id):
        return self.for_user(user_id).order_by(Routine.created_at.desc()).all()


routine_repo = RoutineRepository()
