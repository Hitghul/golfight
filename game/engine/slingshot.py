import math

from game.engine.physics import reset_body_momentum


class Slingshot:
    def __init__(self, max_power=200, multiplier=5):
        self.mouse_start = (0, 0)
        self.max_power = max_power
        self.multiplier = multiplier

    def start(self, pos, ball):
        self.mouse_start = pos
        reset_body_momentum(ball.body)

    def get_aim_vector(self, current_pos):
        dx = self.mouse_start[0] - current_pos[0]
        dy = self.mouse_start[1] - current_pos[1]
        dist = math.hypot(dx, dy)
        if dist > self.max_power:
            return (dx / dist) * self.max_power, (dy / dist) * self.max_power
        return dx, dy

    def release(self, current_pos, ball):
        vector = self.get_aim_vector(current_pos)
        if math.hypot(*vector) > 10:
            ball.last_safe_pos = ball.pos
            force = (vector[0] * self.multiplier, vector[1] * self.multiplier)
            ball.body.apply_impulse_at_local_point(force)
            return True
        return False
