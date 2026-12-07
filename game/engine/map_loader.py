import json
import random
from pathlib import Path

MAPS_DIR = Path(__file__).resolve().parent.parent / "maps"


def get_random_map_name():
    return random.choice(
        ["map_square.json", "map_triangle.json", "map_octagon.json", "map_hazards.json"]
    )


def load_raw_map_data(filename):
    with open(MAPS_DIR / filename) as f:
        return json.load(f)
