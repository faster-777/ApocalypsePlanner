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