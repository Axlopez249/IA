# Interfaz grafica interactiva en Pygame con pixel art, habitats y telemetria.

from __future__ import annotations

import csv
import math
from collections import deque
from pathlib import Path
from typing import TYPE_CHECKING

import pygame

from agents.actions import Action
from agents.animal import BIRD_METADATA, Variation
from learning.rewards import calculate_reward
from metrics.collector import VARIATION_KEYS, detailed_telemetry, snapshot

if TYPE_CHECKING:
    from environment.world import World

ASSETS_DIR = Path(__file__).with_name("assets")

BIRD_ORDER: tuple[Variation, ...] = (
    Variation.C_FAST,       # Hawks
    Variation.C_RESISTANT,  # Owls
    Variation.H_FAST,       # Ducks
    Variation.H_NORMAL,     # Songbirds
    Variation.H_SLOW,       # Parrots
)

PIXEL_TEMPLATES: dict[str, list[str]] = {
    "c_fast_idle": [
        "....KKKK....",
        "...KBBBBK...",
        "..KBBEYBBK..",
        "..KBBBBYY...",
        "...KBBBBK...",
        "..KWWWWBBK..",
        "..KWWWWBBK..",
        "..KBBBBBBK..",
        "...KBBBBK...",
        "....KBBK....",
        "...KY..YK...",
        "..KKK..KKK..",
    ],
    "c_fast_fly": [
        ".KK......KK.",
        "KWWK.KK.KWWK",
        "KWWWKBBKWWWK",
        ".KWWBBEYWWK.",
        "..KBBBBYY...",
        "...KBBBBK...",
        "..KBBBBBBK..",
        ".KWWKBBKWWK.",
        ".KK..KK..KK.",
        "....KY.YK...",
        "............",
        "............",
    ],
    "c_resistant_idle": [
        "..KK....KK..",
        ".KBBKKKKBBK.",
        ".KBBBBBBBBK.",
        ".KBEEBBEEBK.",
        ".KBEEYYEEBK.",
        ".KBBCCCCBBK.",
        "KWWBBBBBBWWK",
        "KWWBCCCCBWWK",
        ".KWBBBBBBWK.",
        "..KBBBBBBK..",
        "...KY..YK...",
        "..KKK..KKK..",
    ],
    "c_resistant_fly": [
        "KK..KKKK..KK",
        "KWWKBBBBKWWK",
        "KWWBEEEEBWWK",
        ".KWBEEYYBWK.",
        "..KBCCCCBK..",
        ".KWWBBBBWWK.",
        "KWW.KBBK.WWK",
        "KK..KBBK..KK",
        "....KY.YK...",
        "............",
        "............",
        "............",
    ],
    "h_fast_idle": [
        ".....KKK....",
        "....KGGGK...",
        "...KGGYGGK..",
        "...KGGYYYY..",
        "....KWWWK...",
        "..KKKBBBBKK.",
        ".KBBBBWWWWBK",
        "KBBBBBBWWBBK",
        ".KBBBBBBBBK.",
        "..KKKKKKKK..",
        "....KY..YK..",
        "...KKK..KKK.",
    ],
    "h_fast_fly": [
        "....KKK.....",
        "...KGGGK....",
        "..KGGYGGYYY.",
        "...KWWWK....",
        ".KKKBBBBKK..",
        "KWWWWBBBBBK.",
        ".KWWWWBBBBBK",
        "..KKKBBBBBK.",
        ".....KKKKK..",
        "....KY..YK..",
        "............",
        "............",
    ],
    "h_normal_idle": [
        "....KKKK....",
        "...KBBBBK...",
        "..KBBEYBBK..",
        "..KBBBBYY...",
        "...KBCCBK...",
        "..KWWCCBBK..",
        "..KWWBBBBK..",
        "...KBBBBK...",
        "....KKKK....",
        "....KY.YK...",
        "...KKK.KKK..",
        "............",
    ],
    "h_normal_fly": [
        "...KK..KK...",
        "..KWWKKWWK..",
        ".KWWBBBBEYK.",
        "KWW.KBBBBYY.",
        "KK..KBCCBK..",
        "....KBBBBK..",
        "...KWWKBBK..",
        "...KK..KK...",
        "....KY.YK...",
        "............",
        "............",
        "............",
    ],
    "h_slow_idle": [
        "...KKKKK....",
        "..KRRRRRK...",
        ".KRRKEYRRK..",
        ".KRRKYYYY...",
        "..KRBBBBK...",
        ".KYYBBBBBK..",
        ".KGGGBBBBK..",
        ".KGGGBBBBK..",
        "..KBBBBBK...",
        "...KRRRK....",
        "...KY.YK....",
        "..KKK.KKK...",
    ],
    "h_slow_fly": [
        ".KKK....KKK.",
        "KYYYK..KYYYK",
        "KGGGBKKBGGGK",
        ".KRRKEYRRRK.",
        "..KRRKYYYY..",
        ".KGGGBBBBK..",
        "KBBB.KK.BBBK",
        "KKK..KK..KKK",
        "....KRRRK...",
        "....KY.YK...",
        "............",
        "............",
    ],
    "food_beetle": [
        "............",
        "...K....K...",
        "....K..K....",
        "...KKKKKK...",
        "..KBBBBBBK..",
        ".KWWBBBBWWK.",
        ".KBBBBBBBBK.",
        "..KBBBBBBK..",
        ".K.KKKKKK.K.",
        "............",
        "............",
        "............",
    ],
    "food_cricket": [
        "............",
        "..K......K..",
        "...K.KK.K...",
        "..KGGGGGGK..",
        ".KGGGGGGGGK.",
        "..KKGGGGKK..",
        ".K..K..K..K.",
        "K..........K",
        "............",
        "............",
        "............",
        "............",
    ],
    "food_caterpillar": [
        "............",
        "............",
        "............",
        "..KK..KK....",
        ".KGGKKGGKK..",
        "KGGEGGGGGGK.",
        ".KKKKKKKKKK.",
        "..K.K..K.K..",
        "............",
        "............",
        "............",
        "............",
    ],
    "food_cockroach": [
        "............",
        "..K......K..",
        "...K.KK.K...",
        "...KBBBBK...",
        "..KBBBBBBK..",
        ".K.KBBBBK.K.",
        "..KBBBBBBK..",
        ".K..KKKK..K.",
        "............",
        "............",
        "............",
        "............",
    ],
    "food_seed": [
        "............",
        "............",
        "...KK..KK...",
        "..KYYKKYYK..",
        "...KK..KK...",
        ".....KK.....",
        "....KYYK....",
        "..KK.KK.KK..",
        ".KYYK..KYYK.",
        "..KK....KK..",
        "............",
        "............",
    ],
    "food_fruit": [
        ".....KK.....",
        "....KGGK....",
        ".....KK.....",
        "...KKKKKK...",
        "..KRRRRRRK..",
        ".KRRWRRRRRK.",
        ".KRRRRRRRRK.",
        "..KRRRRRRK..",
        "...KKKKKK...",
        "............",
        "............",
        "............",
    ],
    "food_corn": [
        "....KKKK....",
        "...KYYYYK...",
        "..KYYKYYYK..",
        "..KYYYYYYK..",
        "..KYYKYYYK..",
        "..KYYYYYYK..",
        ".KGGKYYKGGK.",
        ".KGGKKKKGGK.",
        "..KK....KK..",
        "............",
        "............",
        "............",
    ],
}

PALETTES: dict[str, dict[str, tuple[int, int, int, int]]] = {
    "c_fast": {
        "K": (25, 25, 35, 255),
        "B": (148, 163, 184, 255),
        "W": (226, 232, 240, 255),
        "E": (250, 204, 21, 255),
        "Y": (245, 158, 11, 255),
        "C": (248, 113, 113, 255),
    },
    "c_resistant": {
        "K": (24, 18, 30, 255),
        "B": (120, 85, 58, 255),
        "W": (87, 60, 40, 255),
        "E": (253, 224, 71, 255),
        "Y": (234, 179, 8, 255),
        "C": (214, 195, 165, 255),
    },
    "h_fast": {
        "K": (20, 30, 35, 255),
        "B": (146, 94, 52, 255),
        "W": (241, 245, 249, 255),
        "G": (22, 101, 52, 255),
        "Y": (250, 204, 21, 255),
        "E": (15, 23, 42, 255),
    },
    "h_normal": {
        "K": (15, 25, 45, 255),
        "B": (59, 130, 246, 255),
        "W": (147, 197, 253, 255),
        "C": (251, 146, 60, 255),
        "Y": (253, 224, 71, 255),
        "E": (255, 255, 255, 255),
    },
    "h_slow": {
        "K": (30, 20, 20, 255),
        "R": (239, 68, 68, 255),
        "B": (37, 99, 235, 255),
        "G": (34, 197, 94, 255),
        "Y": (250, 204, 21, 255),
        "E": (255, 255, 255, 255),
    },
    "food_beetle": {
        "K": (20, 20, 28, 255),
        "B": (79, 70, 229, 255),
        "W": (129, 140, 248, 255),
    },
    "food_cricket": {
        "K": (20, 35, 20, 255),
        "G": (101, 163, 13, 255),
    },
    "food_caterpillar": {
        "K": (20, 40, 20, 255),
        "G": (74, 222, 128, 255),
        "E": (250, 204, 21, 255),
    },
    "food_cockroach": {
        "K": (35, 20, 15, 255),
        "B": (146, 64, 14, 255),
    },
    "food_seed": {
        "K": (85, 60, 25, 255),
        "Y": (253, 224, 71, 255),
    },
    "food_fruit": {
        "K": (45, 15, 20, 255),
        "R": (244, 63, 94, 255),
        "W": (254, 205, 211, 255),
        "G": (34, 197, 94, 255),
    },
    "food_corn": {
        "K": (60, 50, 15, 255),
        "Y": (250, 204, 21, 255),
        "G": (34, 197, 94, 255),
    },
}


def _build_surface_from_template(name: str, palette_key: str) -> pygame.Surface:
    rows = PIXEL_TEMPLATES[name]
    palette = PALETTES[palette_key]
    surf = pygame.Surface((12, 12), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and ch in palette:
                surf.set_at((x, y), palette[ch])
    return surf


def load_or_create_sprites(tile_size: int) -> dict[str, pygame.Surface]:
    """Carga PNGs desde visualization/assets/ o crea plantillas pixel art si faltan."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    sprites: dict[str, pygame.Surface] = {}

    for key in PIXEL_TEMPLATES:
        png_path = ASSETS_DIR / f"{key}.png"
        if png_path.exists():
            raw = pygame.image.load(str(png_path)).convert_alpha()
        else:
            palette_key = key if key.startswith("food_") else key.rsplit("_", 1)[0]
            raw = _build_surface_from_template(key, palette_key)
            pygame.image.save(raw, str(png_path))

        target_dim = int(tile_size * 0.92) if not key.startswith("food_") else int(tile_size * 0.72)
        sprites[key] = pygame.transform.scale(raw, (target_dim, target_dim))

    return sprites


def build_habitat_background(
    width_cells: int,
    height_cells: int,
    tile: int,
) -> pygame.Surface:
    """Dibuja el mapa 2D con los 4 habitats visuales inspirados en el boceto."""
    map_w = width_cells * tile
    map_h = height_cells * tile
    bg = pygame.Surface((map_w, map_h))
    half_x = width_cells // 2
    half_y = height_cells // 2

    for gx in range(width_cells):
        for gy in range(height_cells):
            rect = pygame.Rect(gx * tile, gy * tile, tile, tile)
            checker = (gx + gy) % 2 == 0

            if gx < half_x and gy < half_y:
                color = (26, 36, 58) if checker else (31, 43, 68)
            elif gx >= half_x and gy < half_y:
                color = (64, 114, 72) if checker else (71, 124, 79)
            elif gx < half_x and gy >= half_y:
                dist_shore = math.hypot(gx - (half_x * 0.42), gy - (half_y + (height_cells - half_y) * 0.55))
                if dist_shore < min(half_x, height_cells - half_y) * 0.68:
                    color = (37, 118, 179) if checker else (43, 130, 194)
                elif dist_shore < min(half_x, height_cells - half_y) * 0.85:
                    color = (194, 178, 128) if checker else (205, 189, 138)
                else:
                    color = (56, 128, 72) if checker else (62, 138, 78)
            else:
                color = (66, 146, 76) if checker else (74, 156, 84)

            pygame.draw.rect(bg, color, rect)

    # Luna creciente y estrellas en bosque nocturno (arriba-izquierda)
    moon_x, moon_y = int(tile * 2.2), int(tile * 1.6)
    pygame.draw.circle(bg, (253, 240, 138), (moon_x, moon_y), int(tile * 0.65))
    pygame.draw.circle(bg, (26, 36, 58), (moon_x + int(tile * 0.25), moon_y - int(tile * 0.12)), int(tile * 0.55))
    for sx, sy in [(1, 1), (4, 1), (6, 2), (2, 4), (8, 1), (10, 3)]:
        if sx < half_x and sy < half_y:
            pygame.draw.rect(bg, (248, 250, 252), (sx * tile + 6, sy * tile + 6, 3, 3))

    pygame.draw.rect(bg, (78, 52, 34), (0, int(tile * 3.2), int(tile * 6.5), 6))

    # Sol y rama alta en cuadrante superior derecho
    sun_x, sun_y = map_w - int(tile * 1.8), int(tile * 1.5)
    pygame.draw.circle(bg, (253, 224, 71), (sun_x, sun_y), int(tile * 0.7))
    pygame.draw.rect(bg, (101, 67, 33), (map_w - int(tile * 6.5), int(tile * 2.8), int(tile * 6.5), 6))

    # Ondas en el lago (abajo-izquierda)
    for wx, wy in [(3, half_y + 3), (5, half_y + 5), (2, half_y + 6), (6, half_y + 4)]:
        if wx < half_x and wy < height_cells:
            px, py = wx * tile + 4, wy * tile + 10
            pygame.draw.line(bg, (147, 210, 250), (px, py), (px + 10, py), 2)

    # Arbol en pradera (abajo-derecha)
    tree_x, tree_y = map_w - int(tile * 2.2), map_h - int(tile * 2.6)
    pygame.draw.rect(bg, (101, 67, 33), (tree_x - 4, tree_y, 8, int(tile * 1.6)))
    pygame.draw.circle(bg, (34, 139, 58), (tree_x, tree_y - 4), int(tile * 0.95))
    pygame.draw.circle(bg, (46, 168, 72), (tree_x - 6, tree_y - 8), int(tile * 0.65))

    grid_surf = pygame.Surface((map_w, map_h), pygame.SRCALPHA)
    for gx in range(width_cells + 1):
        pygame.draw.line(grid_surf, (255, 255, 255, 22), (gx * tile, 0), (gx * tile, map_h), 1)
    for gy in range(height_cells + 1):
        pygame.draw.line(grid_surf, (255, 255, 255, 22), (0, gy * tile), (map_w, gy * tile), 1)
    bg.blit(grid_surf, (0, 0))

    return bg


def export_paper_artifacts(
    history: list[dict[str, object]],
    output_dir: Path = Path("results"),
) -> tuple[Path, Path]:
    """Exporta CSV de telemetria y graficas en alta resolucion para el paper final."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "pygame_telemetry.csv"
    png_path = output_dir / "pygame_paper_charts.png"

    if not history:
        return csv_path, png_path

    fieldnames = list(history[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(history)

    try:
        import matplotlib.pyplot as plt

        steps = [int(row["step"]) for row in history]
        fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

        for var in BIRD_ORDER:
            meta = BIRD_METADATA[var]
            vals = [int(row[f"{var.value}_alive"]) for row in history]
            axes[0].plot(steps, vals, linewidth=2, label=meta["short_name"])
        axes[0].set_title("Dinámica Poblacional por Especie")
        axes[0].set_xlabel("Paso (Step)")
        axes[0].set_ylabel("Individuos Vivos")
        axes[0].legend(fontsize=8)
        axes[0].grid(alpha=0.25)

        axes[1].plot(steps, [int(r["herbivores"]) for r in history], label="Herbívoros", color="forestgreen", linewidth=2)
        axes[1].plot(steps, [int(r["carnivores"]) for r in history], label="Carnívoros", color="firebrick", linewidth=2)
        axes[1].plot(steps, [int(r["food"]) for r in history], label="Comida", color="goldenrod", linestyle="--")
        axes[1].set_title("Balance Trófico y Recursos")
        axes[1].set_xlabel("Paso (Step)")
        axes[1].set_ylabel("Cantidad")
        axes[1].legend(fontsize=8)
        axes[1].grid(alpha=0.25)

        last = history[-1]
        names = [BIRD_METADATA[v]["short_name"] for v in BIRD_ORDER]
        repro = [int(last[f"{v.value}_reproduced"]) for v in BIRD_ORDER]
        food_t = [int(last[f"{v.value}_food_taken"]) for v in BIRD_ORDER]
        x_idx = range(len(names))
        axes[2].bar([i - 0.18 for i in x_idx], repro, width=0.36, label="Nacimientos")
        axes[2].bar([i + 0.18 for i in x_idx], food_t, width=0.36, label="Alimento / Cazas")
        axes[2].set_xticks(list(x_idx))
        axes[2].set_xticklabels(names, rotation=20)
        axes[2].set_title("Actividad Acumulada por Ave")
        axes[2].legend(fontsize=8)
        axes[2].grid(alpha=0.25)

        fig.tight_layout()
        fig.savefig(png_path, dpi=180)
        plt.close(fig)
    except Exception:
        pass

    return csv_path, png_path


def run_pygame_simulation(
    world: "World",
    steps: int | None = None,
    policy_label: str = "RULE-BASED + SUPERVISORS",
) -> None:
    """Ejecuta la simulacion visual interactiva en Pygame."""
    pygame.init()
    pygame.display.set_caption("Ecosystem AI Simulator — Pixel Art & Telemetry")

    total_steps = steps if steps is not None else world.config.max_steps
    tile = 24
    map_w = world.config.width * tile
    map_h = world.config.height * tile

    win_w = max(1180, map_w + 460)
    win_h = max(850, map_h + 365)
    screen = pygame.display.set_mode((win_w, win_h))
    clock = pygame.time.Clock()

    font_title = pygame.font.SysFont("consolas", 18, bold=True)
    font_sub = pygame.font.SysFont("consolas", 13, bold=True)
    font_sm = pygame.font.SysFont("consolas", 12)
    font_xs = pygame.font.SysFont("consolas", 11)

    sprites = load_or_create_sprites(tile)
    habitat_bg = build_habitat_background(world.config.width, world.config.height, tile)
    active_policies: dict[str, set[str]] = {}
    for animal in world.animals:
        policy = animal.policy
        policy_name = type(policy).__name__
        if policy_name == "NeuralPolicy":
            policy_label_text = (
                f"NeuralPolicy / REINFORCE / exploracion "
                f"{getattr(policy, 'exploration_rate', 0.0):.2f}"
            )
        elif policy_name == "RuleBasedPolicy":
            policy_label_text = "RuleBasedPolicy / reglas"
        else:
            policy_label_text = policy_name
        active_policies.setdefault(animal.species.value, set()).add(policy_label_text)

    map_x = 18
    map_y = 48

    paused = False
    speed_options = [1, 2, 5, 10]
    speed_idx = 0
    step_accumulator = 0.0
    graph_mode = 0
    graph_modes = ("ESPECIES", "ECOSISTEMA", "RECOMPENSA")
    selected_variation: str = "total"
    status_banner = ""

    prev_positions: dict[str, tuple[int, int]] = {
        a.identifier: (a.x, a.y) for a in world.animals
    }
    facing_left: dict[str, bool] = {}

    history: list[dict[str, object]] = []
    recent_decisions: deque[tuple[int, str, str, str, float]] = deque(maxlen=600)
    cumulative_reward = 0.0
    current_step_reward = 0.0

    def record_history_point() -> None:
        snap = snapshot(world)
        telem = detailed_telemetry(world)
        row: dict[str, object] = {
            "step": snap["step"],
            "animals": snap["animals"],
            "herbivores": snap["herbivores"],
            "carnivores": snap["carnivores"],
            "food": snap["food"],
            "births": snap["births"],
            "deaths": snap["deaths"],
            "hunts": snap["hunts"],
            "step_reward": round(current_step_reward, 4),
            "cumulative_reward": round(cumulative_reward, 4),
            "critical_count": sum(
                animal.energy < world.config.rest_energy_threshold
                or animal.age >= world.config.max_age * 0.8
                for animal in world.animals
            ),
        }
        for action in Action:
            row[f"action_{action.value.lower()}"] = sum(
                last_action == action for last_action in world.last_actions.values()
            )
        for key in VARIATION_KEYS:
            for m_key in ("alive", "reproduced", "food_taken", "distance", "avg_energy"):
                row[f"{key}_{m_key}"] = telem[key][m_key]
        history.append(row)

    record_history_point()

    def advance_one_step() -> None:
        nonlocal prev_positions, cumulative_reward, current_step_reward
        if world.step_count >= total_steps or not world.animals:
            return
        old_pos = {a.identifier: (a.x, a.y) for a in world.animals}
        previous_animals = {
            animal.identifier: (animal, animal.energy, animal.alive)
            for animal in world.animals
        }
        previous_hunts = world.hunts
        previous_births = world.births
        world.step()

        step_rewards: list[float] = []
        for identifier, action in world.last_actions.items():
            previous = previous_animals.get(identifier)
            if previous is None:
                continue
            animal, previous_energy, was_alive = previous
            step_rewards.append(
                calculate_reward(
                    animal,
                    action,
                    previous_energy,
                    was_alive,
                    previous_hunts,
                    previous_births,
                    world,
                )
            )
            variation = animal.variation.value if animal.variation else "unknown"
            recent_decisions.append(
                (world.step_count, identifier, variation, action.value, animal.energy)
            )
        current_step_reward = (
            sum(step_rewards) / len(step_rewards) if step_rewards else 0.0
        )
        cumulative_reward += current_step_reward

        for a in world.animals:
            if a.identifier in old_pos:
                ox, _ = old_pos[a.identifier]
                if a.x < ox:
                    facing_left[a.identifier] = True
                elif a.x > ox:
                    facing_left[a.identifier] = False
        prev_positions = old_pos
        record_history_point()

    bird_row_rects: dict[str, pygame.Rect] = {}
    graph_toggle_rect = pygame.Rect(0, 0, 0, 0)
    export_btn_rect = pygame.Rect(0, 0, 0, 0)
    pause_btn_rect = pygame.Rect(0, 0, 0, 0)

    running = True
    while running:
        dt = clock.tick(30) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key in (pygame.K_n, pygame.K_RIGHT):
                    paused = True
                    advance_one_step()
                elif event.key == pygame.K_1:
                    speed_idx = 0
                elif event.key == pygame.K_2:
                    speed_idx = 1
                elif event.key == pygame.K_3:
                    speed_idx = 2
                elif event.key == pygame.K_4:
                    speed_idx = 3
                elif event.key == pygame.K_g:
                    graph_mode = (graph_mode + 1) % len(graph_modes)
                elif event.key == pygame.K_0:
                    selected_variation = "total"
                elif event.key == pygame.K_e:
                    c_path, p_path = export_paper_artifacts(history)
                    status_banner = f"Exportado: {c_path.name} y {p_path.name}"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if pause_btn_rect.collidepoint(mx, my):
                    paused = not paused
                elif graph_toggle_rect.collidepoint(mx, my):
                    graph_five_species = not graph_five_species
                elif export_btn_rect.collidepoint(mx, my):
                    c_path, p_path = export_paper_artifacts(history)
                    status_banner = f"Exportado: {c_path.name} y {p_path.name}"
                else:
                    clicked_row = False
                    for key, rect in bird_row_rects.items():
                        if rect.collidepoint(mx, my):
                            selected_variation = key
                            clicked_row = True
                            break
                    if not clicked_row and map_x <= mx < map_x + map_w and map_y <= my < map_y + map_h:
                        gx = (mx - map_x) // tile
                        gy = (my - map_y) // tile
                        hit = next((a for a in world.animals if a.alive and a.x == gx and a.y == gy), None)
                        if hit and hit.variation is not None:
                            selected_variation = hit.variation.value

        if not paused and world.step_count < total_steps and world.animals:
            steps_per_sec = 4.0 * speed_options[speed_idx]
            step_accumulator += dt * steps_per_sec
            while step_accumulator >= 1.0 and world.step_count < total_steps and world.animals:
                advance_one_step()
                step_accumulator -= 1.0

        screen.fill((15, 23, 42))

        # Barra superior
        title_surf = font_title.render(
            f"ECOSYSTEM AI  |  {policy_label}  |  SEMILLA MUNDO {world.config.seed}",
            True,
            (248, 250, 252),
        )
        screen.blit(title_surf, (18, 12))

        pause_btn_rect = pygame.Rect(win_w - 310, 10, 145, 28)
        pygame.draw.rect(
            screen,
            (217, 119, 6) if paused else (22, 163, 74),
            pause_btn_rect,
            border_radius=6,
        )
        p_txt = font_sm.render("REANUDAR [SPACE]" if paused else "PAUSAR [SPACE]", True, (255, 255, 255))
        screen.blit(p_txt, (pause_btn_rect.x + 12, pause_btn_rect.y + 7))

        export_btn_rect = pygame.Rect(win_w - 155, 10, 137, 28)
        pygame.draw.rect(screen, (37, 99, 235), export_btn_rect, border_radius=6)
        e_txt = font_sm.render("EXPORTAR [E]", True, (255, 255, 255))
        screen.blit(e_txt, (export_btn_rect.x + 18, export_btn_rect.y + 7))

        # Mapa 2D con habitats
        pygame.draw.rect(screen, (51, 65, 85), (map_x - 3, map_y - 3, map_w + 6, map_h + 6), border_radius=4)
        screen.blit(habitat_bg, (map_x, map_y))

        for food in world.foods:
            sprite_key = f"food_{food.kind}"
            spr = sprites.get(sprite_key, sprites["food_seed"])
            fx = map_x + food.x * tile + (tile - spr.get_width()) // 2
            fy = map_y + food.y * tile + (tile - spr.get_height()) // 2
            screen.blit(spr, (fx, fy))

        cell_counts: dict[tuple[int, int], int] = {}
        ticks = pygame.time.get_ticks()
        critical_count = 0
        for animal in world.animals:
            if not animal.alive:
                continue
            cell_counts[(animal.x, animal.y)] = cell_counts.get((animal.x, animal.y), 0) + 1
            var_key = animal.variation.value if animal.variation else "h_normal"
            last_act = world.last_actions.get(animal.identifier)
            is_flying = last_act in (Action.MOVE, Action.FLEE, Action.HUNT)
            if is_flying and (ticks // 180) % 2 == 0:
                frame_key = f"{var_key}_fly"
            else:
                frame_key = f"{var_key}_idle"

            spr = sprites.get(frame_key, sprites["h_normal_idle"])
            if facing_left.get(animal.identifier, False):
                spr = pygame.transform.flip(spr, True, False)

            bob = -2 if (is_flying and (ticks // 180) % 2 == 0) else 0
            ax = map_x + animal.x * tile + (tile - spr.get_width()) // 2
            ay = map_y + animal.y * tile + (tile - spr.get_height()) // 2 + bob

            if selected_variation == var_key:
                pygame.draw.circle(
                    screen,
                    (255, 255, 255),
                    (map_x + animal.x * tile + tile // 2, map_y + animal.y * tile + tile // 2),
                    tile // 2 + 1,
                    1,
                )

            screen.blit(spr, (ax, ay))

            e_ratio = max(0.0, min(1.0, animal.energy / world.config.max_energy))
            bar_w = tile - 6
            bx = map_x + animal.x * tile + 3
            by = map_y + animal.y * tile - 2
            pygame.draw.rect(screen, (15, 23, 42), (bx, by, bar_w, 3))
            bar_col = (74, 222, 128) if e_ratio > 0.45 else (248, 113, 113)
            pygame.draw.rect(screen, bar_col, (bx, by, int(bar_w * e_ratio), 3))

            low_energy = animal.energy < world.config.rest_energy_threshold
            old_age = animal.age >= world.config.max_age * 0.8
            if low_energy or old_age:
                critical_count += 1
                alert_color = (248, 113, 113) if low_energy else (250, 204, 21)
                pygame.draw.circle(
                    screen,
                    alert_color,
                    (map_x + animal.x * tile + tile // 2, map_y + animal.y * tile + tile // 2),
                    tile // 2 - 1,
                    2,
                )

        for (cx, cy), cnt in cell_counts.items():
            if cnt > 1:
                badge = font_xs.render(f"x{cnt}", True, (255, 255, 255))
                bg_b = pygame.Surface((badge.get_width() + 4, badge.get_height() + 2))
                bg_b.fill((15, 23, 42))
                bx = map_x + (cx + 1) * tile - bg_b.get_width()
                by = map_y + (cy + 1) * tile - bg_b.get_height()
                screen.blit(bg_b, (bx, by))
                screen.blit(badge, (bx + 2, by + 1))

        # Titulos de los biomas encima de comida y aves
        biome_labels = [
            ("NIGHT FOREST (Owls)", (map_x + 8, map_y + 6), (192, 132, 252)),
            ("HIGHLAND CANOPY (Hawks & Parrots)", (map_x + map_w - 255, map_y + 6), (253, 224, 71)),
            ("LAKE & SHORE (Ducks)", (map_x + 8, map_y + map_h - 18), (125, 211, 252)),
            ("SEED MEADOW (Songbirds)", (map_x + map_w - 190, map_y + map_h - 18), (134, 239, 172)),
        ]
        for text, pos, col in biome_labels:
            lbl = font_sm.render(text, True, col)
            bg_pill = lbl.get_rect(topleft=pos).inflate(6, 2)
            pygame.draw.rect(screen, (15, 23, 42), bg_pill, border_radius=3)
            screen.blit(lbl, pos)

        # Panel lateral derecho (leyenda de alimentos + controles + supervisores)
        side_x = map_x + map_w + 18
        side_w = win_w - side_x - 18
        pygame.draw.rect(screen, (30, 41, 59), (side_x, map_y, side_w, map_h), border_radius=8)

        screen.blit(font_sub.render("RECURSOS", True, (248, 250, 252)), (side_x + 12, map_y + 10))
        food_legend = [
            ("food_beetle", "Escarabajo (Insecto)"),
            ("food_cricket", "Grillo (Insecto)"),
            ("food_caterpillar", "Oruga (Insecto)"),
            ("food_cockroach", "Cucaracha (Insecto)"),
            ("food_seed", "Semillas"),
            ("food_fruit", "Frutas / Bayas"),
            ("food_corn", "Maiz"),
        ]
        for idx, (fkey, label) in enumerate(food_legend):
            fy = map_y + 38 + idx * 24
            screen.blit(sprites[fkey], (side_x + 14, fy))
            screen.blit(font_sm.render(label, True, (203, 213, 225)), (side_x + 40, fy + 2))

        ctrl_y = map_y + 225
        pygame.draw.line(screen, (51, 65, 85), (side_x + 10, ctrl_y), (side_x + side_w - 10, ctrl_y), 1)
        controls = [
            f"Velocidad: {speed_options[speed_idx]}x  (Teclas 1-4)",
            "Paso: [N] / flecha derecha",
            "Filtro: clic en especie | limpiar [0]",
            f"Grafica [G]: {graph_modes[graph_mode]}  |  Exportar [E]",
        ]
        for idx, line in enumerate(controls):
            screen.blit(font_xs.render(line, True, (148, 163, 184)), (side_x + 12, ctrl_y + 9 + idx * 17))

        sup_y = ctrl_y + 78
        pygame.draw.line(screen, (51, 65, 85), (side_x + 10, sup_y), (side_x + side_w - 10, sup_y), 1)
        screen.blit(font_sub.render("SUPERVISORES COLECTIVOS", True, (56, 189, 248)), (side_x + 12, sup_y + 8))
        h_obj = world.objectives.get(next((s for s in world.objectives if s.value == "herbivore"), None))
        c_obj = world.objectives.get(next((s for s in world.objectives if s.value == "carnivore"), None))
        h_obj_txt = h_obj.value.upper() if h_obj else "AUTONOMO"
        c_obj_txt = c_obj.value.upper() if c_obj else "AUTONOMO"
        screen.blit(font_sm.render(f"Herbivoros: {h_obj_txt}", True, (74, 222, 128)), (side_x + 12, sup_y + 32))
        screen.blit(font_sm.render(f"Carnivoros: {c_obj_txt}", True, (248, 113, 113)), (side_x + 12, sup_y + 52))

        policy_y = sup_y + 76
        pygame.draw.line(screen, (51, 65, 85), (side_x + 10, policy_y), (side_x + side_w - 10, policy_y), 1)
        screen.blit(font_sub.render("POLITICAS INDIVIDUALES", True, (250, 204, 21)), (side_x + 12, policy_y + 7))
        for idx, (species_key, species_label) in enumerate((
            ("herbivore", "Herbivoros"),
            ("carnivore", "Carnivoros"),
        )):
            descriptions = sorted(active_policies.get(species_key, set()))
            policy_text = "; ".join(descriptions) if descriptions else "Sin individuos activos"
            if len(policy_text) > 48:
                policy_text = policy_text[:45] + "..."
            policy_color = (74, 222, 128) if species_key == "herbivore" else (248, 113, 113)
            line_y = policy_y + 27 + idx * 20
            screen.blit(font_xs.render(species_label.upper(), True, policy_color), (side_x + 12, line_y))
            screen.blit(font_xs.render(policy_text, True, (226, 232, 240)), (side_x + 98, line_y))

        if status_banner:
            screen.blit(font_xs.render(status_banner, True, (250, 204, 21)), (side_x + 12, map_y + map_h - 22))

        # Panel inferior de datos
        panel_y = map_y + map_h + 14
        panel_h = win_h - panel_y - 14
        left_w = int((win_w - 48) * 0.48)
        right_x = 18 + left_w + 12
        right_w = win_w - right_x - 18

        pygame.draw.rect(screen, (30, 41, 59), (18, panel_y, left_w, panel_h), border_radius=8)
        screen.blit(font_sub.render("DATA: ENVIRONMENT & POPULATION COMPARISON", True, (248, 250, 252)), (30, panel_y + 10))

        graph_toggle_rect = pygame.Rect(18 + left_w - 150, panel_y + 7, 138, 22)
        pygame.draw.rect(screen, (51, 65, 85), graph_toggle_rect, border_radius=5)
        g_lbl = graph_modes[graph_mode]
        g_surf = font_xs.render(g_lbl, True, (226, 232, 240))
        screen.blit(g_surf, g_surf.get_rect(center=graph_toggle_rect.center))

        env_line = (
            f"Time (Step): {world.step_count}/{total_steps}   |   "
            f"Food on Map: {len(world.foods)}   |   "
            f"Alive: {len(world.animals)} (H:{sum(1 for a in world.animals if a.species.value=='herbivore')} "
            f"C:{sum(1 for a in world.animals if a.species.value=='carnivore')})"
        )
        screen.blit(font_sm.render(env_line, True, (250, 204, 21)), (30, panel_y + 34))

        gx0, gy0 = 42, panel_y + 60
        gw, gh = left_w - 40, panel_h - 82
        pygame.draw.rect(screen, (15, 23, 42), (gx0, gy0, gw, gh), border_radius=6)

        if len(history) >= 2:
            if graph_mode == 0:
                series_defs = [
                    (f"{v.value}_alive", BIRD_METADATA[v]["color"], BIRD_METADATA[v]["short_name"])
                    for v in BIRD_ORDER
                ]
            elif graph_mode == 1:
                series_defs = [
                    ("herbivores", (74, 222, 128), "Herbivores"),
                    ("carnivores", (248, 113, 113), "Carnivores"),
                    ("food", (250, 204, 21), "Food"),
                ]
            else:
                series_defs = [
                    ("cumulative_reward", (56, 189, 248), "Reward promedio acumulado"),
                    ("step_reward", (250, 204, 21), "Reward promedio/paso"),
                ]

            graph_values = [
                float(row[col])
                for row in history
                for col, _, _ in series_defs
            ]
            min_val = min(0.0, min(graph_values))
            max_val = max(1.0, max(graph_values))
            value_span = max(max_val - min_val, 1.0)
            plot_top = gy0 + 24
            plot_h = gh - 24

            for frac in (0.25, 0.5, 0.75, 1.0):
                ly = plot_top + plot_h - int(plot_h * frac)
                pygame.draw.line(screen, (30, 41, 59), (gx0, ly), (gx0 + gw, ly), 1)
                grid_value = min_val + value_span * frac
                val_txt = font_xs.render(f"{grid_value:.1f}", True, (100, 116, 139))
                screen.blit(val_txt, (gx0 - 24, ly - 6))

            n_pts = len(history)
            for col_name, color, _ in series_defs:
                pts = []
                for idx, row in enumerate(history):
                    px = gx0 + int((idx / max(1, n_pts - 1)) * (gw - 8)) + 4
                    value_ratio = (float(row[col_name]) - min_val) / value_span
                    py = plot_top + plot_h - int(value_ratio * (plot_h - 8)) - 4
                    pts.append((px, py))
                if len(pts) >= 2:
                    pygame.draw.lines(screen, color, False, pts, 2)

            legend_items = [
             (color, font_xs.render(name, True, (226, 232, 240)))
             for _, color, name in series_defs
            ]
            item_gap = 12
            total_legend_w = sum(14 + t_s.get_width() for _, t_s in legend_items) + item_gap * (len(legend_items) - 1)
            lx = gx0 + (gw - total_legend_w) // 2
            for color, t_s in legend_items:
                pygame.draw.rect(screen, color, (lx, gy0 + 6, 10, 10))
                screen.blit(t_s, (lx + 14, gy0 + 5))
                lx += 14 + t_s.get_width() + item_gap

        # Panel derecho: Birds Alive + 4 tarjetas de metricas
        pygame.draw.rect(screen, (30, 41, 59), (right_x, panel_y, right_w, panel_h), border_radius=8)
        screen.blit(font_sub.render("BIRDS (CLIC PARA FILTRAR TELEMETRIA)", True, (248, 250, 252)), (right_x + 12, panel_y + 10))

        telem = detailed_telemetry(world)
        bird_row_rects.clear()

        items: list[tuple[str, str, tuple[int, int, int], pygame.Surface | None]] = [
            ("total", "All Birds (Total)", (56, 189, 248), None)
        ]
        for var in BIRD_ORDER:
            meta = BIRD_METADATA[var]
            items.append(
                (
                    var.value,
                    f"{meta['short_name']} ({var.value.upper()})",
                    meta["color"],
                    sprites[f"{var.value}_idle"],
                )
            )

        col_w = (right_w - 32) // 2
        for idx, (key, title, col, icon) in enumerate(items):
            c_idx = idx % 2
            r_idx = idx // 2
            rx = right_x + 12 + c_idx * (col_w + 8)
            ry = panel_y + 34 + r_idx * 27
            rect = pygame.Rect(rx, ry, col_w, 24)
            bird_row_rects[key] = rect

            is_sel = selected_variation == key
            pygame.draw.rect(
                screen,
                (51, 65, 85) if is_sel else (22, 30, 46),
                rect,
                border_radius=5,
            )
            if is_sel:
                pygame.draw.rect(screen, col, rect, 2, border_radius=5)

            tx_offset = rx + 8
            if icon is not None:
                mini = pygame.transform.scale(icon, (18, 18))
                screen.blit(mini, (rx + 6, ry + 3))
                tx_offset = rx + 30

            alive_num = telem[key]["alive"]
            row_txt = font_xs.render(f"{title}: Alive {alive_num}", True, col if is_sel else (226, 232, 240))
            screen.blit(row_txt, (tx_offset, ry + 6))

        sel_stats = telem[selected_variation]
        sel_title = (
            "ALL BIRDS"
            if selected_variation == "total"
            else BIRD_METADATA[Variation(selected_variation)]["short_name"].upper()
        )
        reward_line = (
            f"Reward prom. acumulado: {cumulative_reward:+.2f}  |  "
            f"Paso: {current_step_reward:+.2f}  |  "
            f"Estado critico: {critical_count}"
        )
        reward_color = (248, 113, 113) if critical_count else (250, 204, 21)
        screen.blit(font_xs.render(reward_line, True, reward_color), (right_x + 12, panel_y + 119))

        cards_y = panel_y + 144
        cards_h = 58
        card_w = (right_w - 42) // 4
        cards = [
            ("ALIVE #", f"{sel_stats['alive']}", f"Avg E: {sel_stats['avg_energy']}", (74, 222, 128)),
            ("REPRODUCED #", f"{sel_stats['reproduced']}", sel_title, (250, 204, 21)),
            ("FOOD / HUNTS #", f"{sel_stats['food_taken']}", sel_title, (56, 189, 248)),
            ("DISTANCE #", f"{sel_stats['distance']}", "Cells moved", (192, 132, 252)),
        ]
        for idx, (c_label, c_val, c_sub, c_col) in enumerate(cards):
            cx = right_x + 12 + idx * (card_w + 6)
            c_rect = pygame.Rect(cx, cards_y, card_w, cards_h)
            pygame.draw.rect(screen, (15, 23, 42), c_rect, border_radius=6)
            screen.blit(font_xs.render(c_label, True, (148, 163, 184)), (cx + 8, cards_y + 8))

            # Renderizar el número primero para medir su ancho en píxeles
            val_surf = font_title.render(c_val, True, c_col)
            screen.blit(val_surf, (cx + 8, cards_y + 26))

            # Dibujar el subtítulo 8px a la derecha de donde termina el número
            sub_x = cx + 8 + val_surf.get_width() + 8
            screen.blit(font_xs.render(c_sub, True, (148, 163, 184)), (sub_x, cards_y + 32))

        log_y = cards_y + cards_h + 8
        pygame.draw.line(
            screen,
            (51, 65, 85),
            (right_x + 12, log_y),
            (right_x + right_w - 12, log_y),
            1,
        )
        screen.blit(font_xs.render("DECISIONES RECIENTES", True, (148, 163, 184)), (right_x + 12, log_y + 4))
        selected_decisions = [
            item
            for item in reversed(recent_decisions)
            if selected_variation == "total" or item[1] == selected_variation
        ][:4]
        if selected_decisions:
            for idx, (decision_step, identifier, variation, action, energy) in enumerate(selected_decisions):
                bird_name = BIRD_METADATA[Variation(variation)]["short_name"] if variation in Variation._value2member_map_ else variation
                action_color = (248, 113, 113) if action in (Action.FLEE.value, Action.HUNT.value) else (56, 189, 248)
                line = f"t{decision_step:03d} #{identifier[:5]} {bird_name:<8} {action:<9} E {energy:4.1f}"
                screen.blit(font_xs.render(line, True, action_color), (right_x + 12, log_y + 20 + idx * 15))
        else:
            screen.blit(font_xs.render("Aun no hay decisiones registradas", True, (100, 116, 139)), (right_x + 12, log_y + 22))

        pygame.display.flip()

    export_paper_artifacts(history)
    pygame.quit()