from math import isfinite

from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, SelectField, StringField
from wtforms.validators import (
    InputRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)


def valid_macro(form, field):
    if field.data is None:  # FloatField already reported a conversion error.
        return
    if not isfinite(field.data) or field.data < 0:
        raise ValidationError("Enter a finite number of zero or more.")


class NutritionForm(FlaskForm):
    name = StringField(
        "Name",
        filters=[lambda value: value.strip() if value else value],
        validators=[InputRequired(), Length(min=1, max=120)],
    )
    calories = IntegerField(
        "Calories",
        validators=[InputRequired(), NumberRange(min=0, max=2**63 - 1)],
    )
    protein = FloatField("Protein (g)", validators=[Optional(), valid_macro])
    carbohydrates = FloatField(
        "Carbohydrates (g)", validators=[Optional(), valid_macro]
    )
    fat = FloatField("Fat (g)", validators=[Optional(), valid_macro])


class MealForm(NutritionForm):
    meal_type = SelectField(
        "Meal type",
        choices=[
            ("breakfast", "Breakfast"),
            ("lunch", "Lunch"),
            ("dinner", "Dinner"),
            ("snack", "Snack"),
            ("other", "Other"),
        ],
        validators=[InputRequired()],
    )


class SavedFoodForm(NutritionForm):
    serving = StringField(
        "Serving",
        filters=[lambda value: value.strip() if value else value],
        validators=[InputRequired(), Length(min=1, max=80)],
    )
