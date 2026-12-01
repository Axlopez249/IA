# Lecturas pequenas del estado del mundo.
from __future__ import annotations
from collections import Counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from environment.world import World

VARIATION_KEYS: tuple[str, ...] = (
    "c_fast",
    "c_resistant",
    "h_fast",
    "h_normal",
    "h_slow",
)

def snapshot(world: "World") -> dict[str, int | float]:
    h_count = sum(1 for a in world.animals if a.species.value == "herbivore")
    c_count = sum(1 for a in world.animals if a.species.value == "carnivore")
    
    h_energy = sum(a.energy for a in world.animals if a.species.value == "herbivore") / (h_count if h_count else 1)
    c_energy = sum(a.energy for a in world.animals if a.species.value == "carnivore") / (c_count if c_count else 1)

    # Contar las variaciones genéticas vivas en este turno
    variations = Counter(animal.variation.value for animal in world.animals if hasattr(animal, 'variation') and animal.variation)
    return {
        "step": world.step_count,
        "animals": len(world.animals),
        "herbivores": h_count,
        "carnivores": c_count,
        "food": len(world.foods),
        "total_energy": round(sum(animal.energy for animal in world.animals), 2),
        "avg_energy_h": round(h_energy, 2),
        "avg_energy_c": round(c_energy, 2),
        "births": world.births,
        "deaths": world.deaths,
        "hunts": world.hunts,
        "genetics": dict(variations)
    }

def detailed_telemetry(world: "World") -> dict[str, dict[str, int | float]]:
    # Devuelve metricas detalladas por cada una de las 5 variaciones y el total.
    result: dict[str, dict[str, int | float]] = {}
    total_alive = 0
    total_reproduced = 0
    total_food_taken = 0
    total_distance = 0
    total_energy = 0.0

    for key in VARIATION_KEYS:
        alive_animals = [
            a
            for a in world.animals
            if a.alive and a.variation is not None and a.variation.value == key
        ]
        alive_count = len(alive_animals)
        avg_e = (
            round(sum(a.energy for a in alive_animals) / alive_count, 1)
            if alive_count
            else 0.0
        )
        stats = world.variation_stats.get(key, {})
        reproduced = int(stats.get("reproduced", 0))
        food_taken = int(stats.get("food_taken", 0))
        distance = int(stats.get("distance", 0))

        result[key] = {
            "alive": alive_count,
            "reproduced": reproduced,
            "food_taken": food_taken,
            "distance": distance,
            "avg_energy": avg_e,
        }

        total_alive += alive_count
        total_reproduced += reproduced
        total_food_taken += food_taken
        total_distance += distance
        total_energy += sum(a.energy for a in alive_animals)

    result["total"] = {
        "alive": total_alive,
        "reproduced": total_reproduced,
        "food_taken": total_food_taken,
        "distance": total_distance,
        "avg_energy": round(total_energy / total_alive, 1) if total_alive else 0.0,
    }
    return result