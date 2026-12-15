from django.conf import settings
from django.db import models


class Shelter(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shelters",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    capacity = models.PositiveIntegerField(default=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Survivor(models.Model):
    shelter = models.ForeignKey(
        Shelter,
        on_delete=models.CASCADE,
        related_name="survivors",
    )
    name = models.CharField(max_length=100)
    profession = models.CharField(max_length=100)
    consumption_factor = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=1.0,
    )

    def __str__(self):
        return self.name


class Resource(models.Model):
    shelter = models.ForeignKey(
        Shelter,
        on_delete=models.CASCADE,
        related_name="resources",
    )
    name = models.CharField(max_length=100)
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )
    unit = models.CharField(max_length=30)
    daily_consumption = models.DecimalField(
        max_digits=8,
        decimal_places=2,
    )

    def __str__(self):
        return self.name


class Simulation(models.Model):
    shelter = models.ForeignKey(
        Shelter,
        on_delete=models.CASCADE,
        related_name="simulations",
    )
    name = models.CharField(max_length=100)
    days = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    initial_data = models.JSONField(default=dict)
    results = models.JSONField(default=dict)

    def __str__(self):
        return self.name


class Event(models.Model):
    EVENT_TYPES = [
        ("arrival", "Прибытие выживших"),
        ("water", "Заражение воды"),
        ("food", "Порча продуктов"),
        ("generator", "Неисправность генератора"),
    ]

    simulation = models.ForeignKey(
        Simulation,
        on_delete=models.CASCADE,
        related_name="events",
    )
    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPES,
    )
    day = models.PositiveIntegerField()
    impact = models.DecimalField(
        max_digits=8,
        decimal_places=2,
    )

    def __str__(self):
        return f"{self.get_event_type_display()} — день {self.day}"