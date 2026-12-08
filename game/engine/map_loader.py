import json
import math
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


def get_outer_poly(walls):
    poly = []
    for x1, y1, x2, y2 in walls:
        poly.append((x1, y1))
        if (x2, y2) == poly[0]:
            return poly
    return poly


def inside_map(pos, walls, margin=0):
    poly = get_outer_poly(walls)
    x, y = pos
    inside = False
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    if not inside:
        return False
    if margin:
        for x1, y1, x2, y2 in walls:
            dx, dy = x2 - x1, y2 - y1
            l2 = dx * dx + dy * dy
            t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / l2)) if l2 else 0
            if math.hypot(x1 + t * dx - x, y1 + t * dy - y) < margin:
                return False
    return True
