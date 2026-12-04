
from flask_wtf import FlaskForm
from wtforms import IntegerField, FloatField, SubmitField
from wtforms.validators import Optional, NumberRange


class GoalsForm(FlaskForm):

    calorie_goal = IntegerField(
        "Daily Calories Goal",
        validators=[
            Optional(),
            NumberRange(min=1, message="Calories must be greater than zero.")
        ]
    )

    protein_goal = FloatField(
        "Protein Goal (g)",
        validators=[
            Optional(),
            NumberRange(min=0, message="Protein cannot be negative.")
        ]
    )

    carbohydrate_goal = FloatField(
        "Carbohydrates Goal (g)",
        validators=[
            Optional(),
            NumberRange(min=0, message="Carbohydrates cannot be negative.")
        ]
    )

    fat_goal = FloatField(
        "Fat Goal (g)",
        validators=[
            Optional(),
            NumberRange(min=0, message="Fat cannot be negative.")
        ]
    )

    target_weight = FloatField(
        "Target Weight (kg)",
        validators=[
            Optional(),
            NumberRange(min=0.01, message="Weight must be positive.")
        ]
    )

    submit = SubmitField("Save Goals")
