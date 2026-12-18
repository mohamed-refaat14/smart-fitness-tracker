from src.models.user import User
from src.repositories.base import Repository


class UserRepository(Repository):
    model = User

    def by_email(self, email):
        return User.query.filter_by(email=email).first()


users = UserRepository()
