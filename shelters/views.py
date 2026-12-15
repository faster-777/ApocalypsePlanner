from django.contrib.auth import login
from django.shortcuts import render, redirect

from .forms import RegisterForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.db.models import Count

from .models import Shelter
from .forms import ShelterForm
from .simulation import calculate_consumption
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .models import Shelter
from .forms import SurvivorForm, ResourceForm

def home(request):
    return render(request, "shelters/home.html")
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = RegisterForm()

    return render(
        request,
        "shelters/register.html",
        {"form": form},
    )
@login_required
def dashboard(request):
    shelters = Shelter.objects.filter(
        owner=request.user
    ).annotate(
        survivor_count=Count("survivors")
    ).order_by("-created_at")

    return render(
        request,
        "shelters/dashboard.html",
        {"shelters": shelters},
    )


@login_required
def shelter_create(request):
    if request.method == "POST":
        form = ShelterForm(request.POST)

        if form.is_valid():
            shelter = form.save(commit=False)
            shelter.owner = request.user
            shelter.save()
            return redirect("dashboard")
    else:
        form = ShelterForm()

    return render(
        request,
        "shelters/shelter_form.html",
        {"form": form},
    )


@login_required
def shelter_detail(request, pk):
    shelter = get_object_or_404(
        Shelter,
        pk=pk,
        owner=request.user,
    )

    analysis = calculate_consumption(shelter)

    return render(
        request,
        "shelters/shelter_detail.html",
        {
            "shelter": shelter,
            "survivors": shelter.survivors.all(),
            "resources": analysis.to_dict("records"),
        },
    )
@login_required
def add_survivor(request, pk):
    shelter = get_object_or_404(
        Shelter, pk=pk, owner=request.user
    )
    form = SurvivorForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        if shelter.survivors.count() >= shelter.capacity:
            form.add_error(None, "Убежище уже заполнено.")
        else:
            survivor = form.save(commit=False)
            survivor.shelter = shelter
            survivor.save()
            return redirect("shelter_detail", pk=pk)

    return render(request, "shelters/item_form.html", {
        "form": form,
        "title": "Добавление выжившего",
        "shelter": shelter,
    })


@login_required
def add_resource(request, pk):
    shelter = get_object_or_404(
        Shelter, pk=pk, owner=request.user
    )
    form = ResourceForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        resource = form.save(commit=False)
        resource.shelter = shelter
        resource.save()
        return redirect("shelter_detail", pk=pk)

    return render(request, "shelters/item_form.html", {
        "form": form,
        "title": "Добавление ресурса",
        "shelter": shelter,
    })