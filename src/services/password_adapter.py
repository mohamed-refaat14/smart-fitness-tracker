from werkzeug.security import check_password_hash, generate_password_hash


class WerkzeugPasswordAdapter:
    def hash(self, password):
        return generate_password_hash(password)

    def verify(self, password, stored_hash):
        return check_password_hash(stored_hash, password)
