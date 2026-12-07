import json
import random
from pathlib import Path

MAPS_DIR = Path(__file__).resolve().parent.parent / "maps"
MAPS = {
    "map_square.json": "Square",
    "map_triangle.json": "Triangle",
    "map_octagon.json": "Octagon",
    "map_hazards.json": "Hazards",
}


def get_random_map_name():
    return random.choice(list(MAPS))


def load_raw_map_data(filename):
    with open(MAPS_DIR / filename) as f:
        return json.load(f)
