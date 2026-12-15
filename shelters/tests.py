from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Shelter, Survivor, Resource, Simulation, Event
from .forms import ShelterForm, ResourceForm, SimulationForm, EventForm
from .simulation import calculate_consumption, run_simulation


class ShelterTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            password="TestPassword123"
        )

        self.shelter = Shelter.objects.create(
            owner=self.user,
            name="Тестовый бункер",
            capacity=10
        )

        Survivor.objects.create(
            shelter=self.shelter,
            name="Алексей",
            profession="Инженер",
            consumption_factor=Decimal("1.0")
        )

        self.resource = Resource.objects.create(
            shelter=self.shelter,
            name="Вода",
            quantity=Decimal("100"),
            unit="л",
            daily_consumption=Decimal("10")
        )

    def test_consumption_calculation(self):
        data = calculate_consumption(self.shelter)

        self.assertEqual(data.iloc[0]["days_left"], 10)

    def test_daily_simulation(self):
        simulation = Simulation.objects.create(
            shelter=self.shelter,
            name="Проверка запасов",
            days=10
        )

        data = run_simulation(simulation)

        self.assertEqual(data.iloc[-1]["Вода"], 0)

    def test_water_contamination(self):
        simulation = Simulation.objects.create(
            shelter=self.shelter,
            name="Заражение воды",
            days=1
        )

        Event.objects.create(
            simulation=simulation,
            event_type="water",
            day=1,
            impact=Decimal("50")
        )

        data = run_simulation(simulation)

        self.assertEqual(data.iloc[-1]["Вода"], 40)

    def test_negative_resource(self):
        form = ResourceForm(data={
            "name": "Вода",
            "quantity": -100,
            "unit": "л",
            "daily_consumption": 10
        })

        self.assertFalse(form.is_valid())

    def test_invalid_capacity(self):
        form = ShelterForm(data={
            "name": "Бункер",
            "description": "",
            "capacity": 0
        })

        self.assertFalse(form.is_valid())

    def test_invalid_simulation_period(self):
        form = SimulationForm(data={
            "name": "Прогноз",
            "days": 500
        })

        self.assertFalse(form.is_valid())

    def test_invalid_event_impact(self):
        form = EventForm(data={
            "event_type": "water",
            "day": 1,
            "impact": 150
        })

        self.assertFalse(form.is_valid())

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 302)

    def test_owner_can_view_shelter(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("shelter_detail", args=[self.shelter.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_foreign_shelter_access(self):
        another_user = User.objects.create_user(
            username="another",
            password="TestPassword123"
        )

        self.client.force_login(another_user)

        response = self.client.get(
            reverse("shelter_detail", args=[self.shelter.pk])
        )

        self.assertEqual(response.status_code, 404)