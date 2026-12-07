import pymunk

from game.engine.constants import COLLISION_TYPE_BALL, FPS


def setup_ball_collision_handler(space):
    def pre_solve(arbiter, space_obj, data):
        arbiter.elasticity = 0.90
        arbiter.friction = 0.35

    space.on_collision(COLLISION_TYPE_BALL, COLLISION_TYPE_BALL, pre_solve=pre_solve)


def create_space():
    space = pymunk.Space()
    space.gravity = (0, 0)
    space.damping = 0.4
    setup_ball_collision_handler(space)
    return space


def update_space(space, substeps=3):
    dt = 1.0 / FPS
    for _ in range(substeps):
        space.step(dt / substeps)


def apply_terrain(ball, hole, zones):
    penalties = [zone.apply(ball, 1 / FPS) for zone in zones].count("WATER_HAZARD")
    hole.apply_gravity(ball)
    return penalties


def reset_body_momentum(body):
    body.velocity = (0, 0)
    body.angular_velocity = 0
    body.angle = 0
