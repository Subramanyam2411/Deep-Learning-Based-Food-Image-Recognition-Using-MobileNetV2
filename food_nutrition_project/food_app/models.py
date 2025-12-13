# Django models
from django.db import models


class FoodItem(models.Model):
    name = models.CharField(max_length=100, unique=True)
    calories = models.FloatField()
    protein = models.FloatField(help_text="In grams")
    carbs = models.FloatField(help_text="In grams")
    fats = models.FloatField(help_text="In grams")

    def __str__(self):
        return self.name
