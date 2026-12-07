from game.engine.constants import SAND_DAMPING
from game.engine.physics import reset_body_momentum


class Zone:
    def __init__(self, x, y, w, h, zone_type):
        self.rect = (x, y, w, h)
        self.zone_type = zone_type

    def contains(self, pos):
        x, y, w, h = self.rect
        return x <= pos[0] < x + w and y <= pos[1] < y + h


class SandZone(Zone):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h, "sand")

    def apply(self, ball, dt):
        if self.contains(ball.pos):
            factor = max(0.0, 1.0 - (SAND_DAMPING * dt))
            ball.body.velocity = (
                ball.body.velocity.x * factor,
                ball.body.velocity.y * factor,
            )


class WaterZone(Zone):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h, "water")

    def apply(self, ball, dt):
        if self.contains(ball.pos):
            reset_body_momentum(ball.body)
            ball.body.position = ball.last_safe_pos
            return "WATER_HAZARD"
        return None
