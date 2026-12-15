from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "password1", "password2"]

from django import forms
from .models import Shelter


class ShelterForm(forms.ModelForm):
    class Meta:
        model = Shelter
        fields = ["name", "description", "capacity"]
        labels = {
            "name": "Название убежища",
            "description": "Описание",
            "capacity": "Вместимость",
        }

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]
        if capacity < 1:
            raise forms.ValidationError(
                "Вместимость должна быть больше нуля."
            )
        return capacity
from django import forms
from .models import Survivor, Resource


class SurvivorForm(forms.ModelForm):
    class Meta:
        model = Survivor
        fields = ["name", "profession", "consumption_factor"]
        labels = {
            "name": "Имя",
            "profession": "Профессия",
            "consumption_factor": "Коэффициент потребления",
        }

    def clean_consumption_factor(self):
        factor = self.cleaned_data["consumption_factor"]
        if factor <= 0:
            raise forms.ValidationError(
                "Коэффициент должен быть больше нуля."
            )
        return factor


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ["name", "quantity", "unit", "daily_consumption"]
        labels = {
            "name": "Название ресурса",
            "quantity": "Количество",
            "unit": "Единица измерения",
            "daily_consumption": "Суточный расход",
        }

    def clean(self):
        data = super().clean()

        for field in ["quantity", "daily_consumption"]:
            value = data.get(field)
            if value is not None and value < 0:
                self.add_error(field, "Значение не может быть отрицательным.")

        return data