import math

from game.engine.constants import FPS, HOLE_RADIUS


class Hole:
    def __init__(self, x, y, radius=HOLE_RADIUS):
        self.pos = (x, y)
        self.radius = radius
        self.influence_radius = radius * 2.0  # 30px around the center
        self.attraction_strength = (
            1400.0  # Reduced: deflects fast balls without excessive suction
        )
        self.capture_speed = 180.0  # Maximum speed for suction
        self.speed_damping_factor = (
            350.0  # The faster the ball, the less it is attracted
        )

    def apply_gravity(self, ball, dt=1.0 / FPS):
        """Applies the physical bowl effect: deflects the trajectory according to the speed"""
        dx = self.pos[0] - ball.body.position.x
        dy = self.pos[1] - ball.body.position.y
        dist = math.hypot(dx, dy)

        if 0 < dist < self.influence_radius:
            nx, ny = dx / dist, dy / dist

            # Non-linear slope: very strong attraction near the edge of the hole
            intensity = 1.0 - (dist / self.influence_radius)
            accel = self.attraction_strength * (intensity**1.5)

            # Speed modulation: a fast ball is less attracted (deflection effect)
            # A slow-moving ball is strongly drawn in (bowl effect)
            ball_speed = ball.body.velocity.length
            speed_factor = 1.0 / (1.0 + ball_speed / self.speed_damping_factor)
            accel *= speed_factor

            # Direct application to speed (avoids being reset by Pymunk substeps)
            vx = ball.body.velocity.x + (nx * accel * dt)
            vy = ball.body.velocity.y + (ny * accel * dt)

            # Damping on the lip of the hole (energy loss from the bowl)
            if dist < self.radius + 5:
                damping = max(0.0, 1.0 - (2.0 * dt))
                vx *= damping
                vy *= damping

            ball.body.velocity = (vx, vy)

    def is_ball_in(self, ball):
        """Determine if the ball has fallen to the bottom of the hole"""
        dist = math.dist(ball.pos, self.pos)
        return (
            dist < (self.radius * 0.75)
            and ball.body.velocity.length < self.capture_speed
        )
