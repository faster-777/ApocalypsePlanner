from django.contrib import admin

from .models import Shelter, Survivor, Resource, Simulation, Event


@admin.register(Shelter)
class ShelterAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "capacity", "created_at")
    search_fields = ("name", "owner__username")


@admin.register(Survivor)
class SurvivorAdmin(admin.ModelAdmin):
    list_display = ("name", "profession", "shelter", "consumption_factor")
    search_fields = ("name", "profession")
    list_filter = ("shelter",)


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("name", "shelter", "quantity", "unit", "daily_consumption")
    search_fields = ("name", "shelter__name")
    list_filter = ("shelter",)


@admin.register(Simulation)
class SimulationAdmin(admin.ModelAdmin):
    list_display = ("name", "shelter", "days", "created_at")
    search_fields = ("name", "shelter__name")
    list_filter = ("shelter", "created_at")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "simulation", "day", "impact")
    search_fields = ("simulation__name", "event_type")
    list_filter = ("event_type",)