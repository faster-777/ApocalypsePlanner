from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Shelter, Survivor, Resource, Simulation, Event


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "password1", "password2"]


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
            raise forms.ValidationError("Вместимость должна быть больше нуля.")
        return capacity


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
            raise forms.ValidationError("Коэффициент должен быть больше нуля.")
        return factor


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ["name", "quantity", "unit", "daily_consumption"]
        labels = {
            "name": "Название ресурса",
            "quantity": "Количество",
            "unit": "Единица измерения",
            "daily_consumption": "Суточный расход на человека",
        }
    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if name.lower() == "day":
            raise forms.ValidationError(
                "Это название зарезервировано системой."
            )

        return name
    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]
        if quantity < 0:
            raise forms.ValidationError("Запас не может быть отрицательным.")
        return quantity

    def clean_daily_consumption(self):
        consumption = self.cleaned_data["daily_consumption"]
        if consumption < 0:
            raise forms.ValidationError("Расход не может быть отрицательным.")
        return consumption


class SimulationForm(forms.ModelForm):
    class Meta:
        model = Simulation
        fields = ["name", "days"]
        labels = {
            "name": "Название симуляции",
            "days": "Продолжительность в днях",
        }

    def clean_days(self):
        days = self.cleaned_data["days"]
        if not 1 <= days <= 365:
            raise forms.ValidationError("Укажите период от 1 до 365 дней.")
        return days


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["event_type", "day", "impact"]
        labels = {
            "event_type": "Тип события",
            "day": "День события",
            "impact": "Величина воздействия",
        }
        help_texts = {
            "impact": "Количество прибывших людей или процент воздействия.",
        }

    def clean(self):
        cleaned_data = super().clean()
        event_type = cleaned_data.get("event_type")
        impact = cleaned_data.get("impact")
        day = cleaned_data.get("day")

        if day is not None and day < 1:
            self.add_error("day", "Номер дня должен быть больше нуля.")

        if impact is not None:
            if impact <= 0:
                self.add_error("impact", "Значение должно быть больше нуля.")
            elif event_type in ("water", "food") and impact > 100:
                self.add_error("impact", "Процент не может превышать 100.")
            elif event_type == "arrival" and impact % 1 != 0:
                self.add_error("impact", "Укажите целое количество людей.")

        return cleaned_data