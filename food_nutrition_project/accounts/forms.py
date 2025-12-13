from django import forms
from .models import UserRegistrationModel

class UserRegistrationForm(forms.ModelForm):
    class Meta:
        model = UserRegistrationModel
        fields = "__all__"
