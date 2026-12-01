# Recursos simples disponibles en el mapa.

from dataclasses import dataclass

FOOD_KINDS: tuple[str, ...] = (
    "beetle",
    "cricket",
    "caterpillar",
    "cockroach",
    "seed",
    "fruit",
    "corn",
)

@dataclass
class Food:
    # Recurso que un herbivoro puede consumir para recuperar energia.

    x: int
    y: int
    energy: float = 4.0
    kind: str = ""

    def __post_init__(self) -> None:
        if not self.kind:
            idx = abs(self.x * 7 + self.y * 13) % len(FOOD_KINDS)



@dataclass
class Water:
    # Punto de agua reservado para una futura extension del entorno.

    x: int
    y: int
