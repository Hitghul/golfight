from game.engine.ball import Ball
from game.engine.constants import BALL_COLOR_P1, BALL_COLOR_P2
from game.engine.hole import Hole
from game.engine.wall import Wall
from game.engine.zone import SandZone, WaterZone


def create_walls(space, raw_walls):
    for x1, y1, x2, y2 in raw_walls:
        Wall(space, (x1, y1), (x2, y2))


def create_zones(raw_zones):
    zones = []
    for zone in raw_zones:
        rect = zone.get("rect", [])
        if len(rect) == 4:
            if zone.get("type") == "sand":
                zones.append(SandZone(*rect))
            elif zone.get("type") == "water":
                zones.append(WaterZone(*rect))
    return zones


def build_level(space, raw_data):
    create_walls(space, raw_data["walls"])
    ball = Ball(
        space, raw_data["start_pos"][0], raw_data["start_pos"][1], color=BALL_COLOR_P1
    )
    hole = Hole(raw_data["hole_pos"][0], raw_data["hole_pos"][1])
    zones = create_zones(raw_data.get("zones", []))
    return ball, hole, zones


def build_versus_level(space, raw_data):
    create_walls(space, raw_data["walls"])
    ball1 = Ball(space, -100, -100, color=BALL_COLOR_P1)
    ball2 = Ball(space, -200, -100, color=BALL_COLOR_P2)
    zones = create_zones(raw_data.get("zones", []))
    return ball1, ball2, zones
