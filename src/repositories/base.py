from src import db


class Repository:
    def get(self, record_id):
        return db.session.get(self.model, record_id)

    def save(self, record):
        db.session.add(record)
        db.session.commit()

    def delete(self, record):
        db.session.delete(record)
        db.session.commit()


class OwnedRepository(Repository):
    def for_user(self, user_id):
        return self.model.query.filter_by(user_id=user_id)

    def get_owned(self, user_id, record_id):
        record = self.get(record_id)
        if record is not None and record.user_id == user_id:
            return record
        return None
