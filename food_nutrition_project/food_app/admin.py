# Django admin registration
from django.contrib import admin
from .models import FoodItem


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ("name", "calories", "protein", "carbs", "fats")
    search_fields = ("name",)
