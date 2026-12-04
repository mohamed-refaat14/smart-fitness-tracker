from src import db


class MealEntry(db.Model):
    __tablename__ = "meal_entries"

    meal_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    date_time = db.Column(db.DateTime, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    meal_type = db.Column(db.String(20), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    protein = db.Column(db.Float, nullable=True)
    carbohydrates = db.Column(db.Float, nullable=True)
    fat = db.Column(db.Float, nullable=True)

    def belongs_to(self, user_id):
        return self.user_id == user_id

    def is_incomplete(self):
        return any(
            value is None
            for value in (self.protein, self.carbohydrates, self.fat)
        )


class SavedFood(db.Model):
    __tablename__ = "saved_foods"

    food_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    name = db.Column(db.String(120), nullable=False)
    serving = db.Column(db.String(80), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    protein = db.Column(db.Float, nullable=True)
    carbohydrates = db.Column(db.Float, nullable=True)
    fat = db.Column(db.Float, nullable=True)

    def belongs_to(self, user_id):
        return self.user_id == user_id

    def to_meal_snapshot(self):
        return {
            "name": self.name,
            "calories": self.calories,
            "protein": self.protein,
            "carbohydrates": self.carbohydrates,
            "fat": self.fat,
        }