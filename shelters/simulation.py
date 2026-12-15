from decimal import Decimal

import pandas as pd


def calculate_consumption(shelter):
    total_factor = sum(
        (survivor.consumption_factor
         for survivor in shelter.survivors.all()),
        Decimal("0"),
    )

    resources = []

    for resource in shelter.resources.all():
        daily = resource.daily_consumption * total_factor

        resources.append({
            "id": resource.pk,
            "name": resource.name,
            "quantity": float(resource.quantity),
            "unit": resource.unit,
            "daily_consumption": float(daily),
            "days_left": (
                round(float(resource.quantity / daily), 2)
                if daily > 0 else None
            ),
        })

    return pd.DataFrame(resources)

def run_simulation(simulation):
    shelter = simulation.shelter
    survivors = list(shelter.survivors.all())
    resources = list(shelter.resources.all())

    total_factor = sum(
        float(s.consumption_factor) for s in survivors
    )

    stocks = {
        resource.name: float(resource.quantity)
        for resource in resources
    }

    events = simulation.events.order_by("day", "id")
    fuel_multiplier = 1.0
    history = []

    history.append({"day": 0, **stocks})

    for day in range(1, simulation.days + 1):
        for event in events:
            if event.day != day:
                continue

            impact = max(0, float(event.impact))

            if event.event_type == "arrival":
                total_factor += int(impact)

            elif event.event_type == "water":
                if "Вода" in stocks:
                    stocks["Вода"] *= 1 - min(impact, 100) / 100

            elif event.event_type == "food":
                if "Еда" in stocks:
                    stocks["Еда"] *= 1 - min(impact, 100) / 100

            elif event.event_type == "generator":
                fuel_multiplier *= 1 + impact / 100

        for resource in resources:
            daily = float(resource.daily_consumption) * total_factor

            if resource.name == "Топливо":
                daily *= fuel_multiplier

            stocks[resource.name] = max(
                0, stocks[resource.name] - daily
            )

        history.append({
            "day": day,
            **{name: round(value, 2) for name, value in stocks.items()},
        })

    return pd.DataFrame(history)