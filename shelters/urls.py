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
]