from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="shelters/login.html"
        ),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("shelter/create/", views.shelter_create, name="shelter_create"),
    path("shelter/<int:pk>/", views.shelter_detail, name="shelter_detail"),
path(
    "shelter/<int:pk>/survivor/add/",
    views.add_survivor,
    name="add_survivor",
),
path(
    "shelter/<int:pk>/resource/add/",
    views.add_resource,
    name="add_resource",
),
path("shelter/<int:pk>/simulation/create/", views.create_simulation, name="create_simulation"),
path("simulation/<int:pk>/", views.simulation_detail, name="simulation_detail"),
path("survivor/<int:pk>/edit/", views.edit_survivor, name="edit_survivor"),
path("survivor/<int:pk>/delete/", views.delete_survivor, name="delete_survivor"),
path("resource/<int:pk>/edit/", views.edit_resource, name="edit_resource"),
path("resource/<int:pk>/delete/", views.delete_resource, name="delete_resource"),
]