import plotly.express as px
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from .models import Survivor, Resource

from .forms import (
    RegisterForm,
    ShelterForm,
    SurvivorForm,
    ResourceForm,
    SimulationForm,
    EventForm,
)
from .models import Shelter, Simulation
from .simulation import calculate_consumption, run_simulation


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
            "simulations": shelter.simulations.order_by("-created_at"),
        },
    )


@login_required
def add_survivor(request, pk):
    shelter = get_object_or_404(
        Shelter, pk=pk, owner=request.user
    )

    form = SurvivorForm(
        request.POST if request.method == "POST" else None
    )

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

    form = ResourceForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["name"]

        if name.lower() == "day":
            form.add_error("name", "Это название зарезервировано системой.")
        elif shelter.resources.filter(name__iexact=name).exists():
            form.add_error("name", "Такой ресурс уже существует.")
        else:
            resource = form.save(commit=False)
            resource.shelter = shelter
            resource.save()
            return redirect("shelter_detail", pk=pk)

    return render(request, "shelters/item_form.html", {
        "form": form,
        "title": "Добавление ресурса",
        "shelter": shelter,
    })


@login_required
def create_simulation(request, pk):
    shelter = get_object_or_404(
        Shelter, pk=pk, owner=request.user
    )

    form = SimulationForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():
        simulation = form.save(commit=False)
        simulation.shelter = shelter
        simulation.save()

        return redirect(
            "simulation_detail", pk=simulation.pk
        )

    return render(request, "shelters/item_form.html", {
        "form": form,
        "title": "Создание симуляции",
        "shelter": shelter,
    })


@login_required
def simulation_detail(request, pk):
    simulation = get_object_or_404(
        Simulation,
        pk=pk,
        shelter__owner=request.user,
    )

    form = EventForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)

        if not 1 <= event.day <= simulation.days:
            form.add_error(
                "day", "День выходит за период симуляции."
            )
        else:
            event.simulation = simulation
            event.save()

            return redirect("simulation_detail", pk=pk)

    data = run_simulation(simulation)

    records = data.to_dict("records")
    simulation.initial_data = records[0]
    simulation.results = records
    simulation.save(
        update_fields=["initial_data", "results"]
    )

    graph = ""
    shortages = []

    columns = [c for c in data.columns if c != "day"]

    if columns:
        fig = px.line(
            data,
            x="day",
            y=columns,
            labels={
                "day": "День",
                "value": "Остаток ресурса",
                "variable": "Ресурс",
            },
            title="Изменение запасов по дням",
            template="plotly_dark",
        )

        fig.update_layout(
            paper_bgcolor="#161e16",
            plot_bgcolor="#101710",
            font_color="#b4d398",
        )

        graph = fig.to_html(
            full_html=False,
            include_plotlyjs="cdn",
        )

        for name in columns:
            depleted = data[data[name] <= 0]

            if not depleted.empty:
                shortages.append({
                    "name": name,
                    "day": int(depleted.iloc[0]["day"]),
                })

        shortages.sort(key=lambda item: item["day"])

    return render(
        request,
        "shelters/simulation_detail.html",
        {
            "simulation": simulation,
            "form": form,
            "graph": graph,
            "shortages": shortages,
            "events": simulation.events.order_by("day"),
        },
    )
@login_required
def edit_survivor(request, pk):
    survivor = get_object_or_404(
        Survivor, pk=pk, shelter__owner=request.user
    )

    form = SurvivorForm(
        request.POST if request.method == "POST" else None,
        instance=survivor,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("shelter_detail", pk=survivor.shelter_id)

    return render(request, "shelters/item_form.html", {
        "form": form,
        "title": "Редактирование выжившего",
        "shelter": survivor.shelter,
    })


@login_required
def delete_survivor(request, pk):
    survivor = get_object_or_404(
        Survivor, pk=pk, shelter__owner=request.user
    )
    shelter_id = survivor.shelter_id

    if request.method == "POST":
        survivor.delete()

    return redirect("shelter_detail", pk=shelter_id)


@login_required
def edit_resource(request, pk):
    resource = get_object_or_404(
        Resource, pk=pk, shelter__owner=request.user
    )

    form = ResourceForm(
        request.POST if request.method == "POST" else None,
        instance=resource,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("shelter_detail", pk=resource.shelter_id)

    return render(request, "shelters/item_form.html", {
        "form": form,
        "title": "Редактирование ресурса",
        "shelter": resource.shelter,
    })


@login_required
def delete_resource(request, pk):
    resource = get_object_or_404(
        Resource, pk=pk, shelter__owner=request.user
    )
    shelter_id = resource.shelter_id

    if request.method == "POST":
        resource.delete()

    return redirect("shelter_detail", pk=shelter_id)