import asyncio

from channels.generic.websocket import AsyncJsonWebsocketConsumer

from game.engine.level_factory import build_level
from game.engine.map_loader import get_random_map_name, load_raw_map_data
from game.engine.physics import create_space, update_space
from game.engine.slingshot import Slingshot
from game.online_consumers import (
    OnlineConsumer,
    games,
    level_message,
    new_game,
    player_to_act,
)


class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        if not self.scope["user"].is_authenticated:
            await self.close()
            return
        await self.accept()
        self.connected = True
        self.score = [0]
        await self.load_level()
        asyncio.create_task(self.game_loop())

    async def disconnect(self, code):
        self.connected = False

    async def load_level(self):
        self.level = load_raw_map_data(get_random_map_name())
        self.space = create_space()
        self.ball, self.hole, self.zones = build_level(self.space, self.level)
        self.slingshot = Slingshot()
        self.hits = [0]
        await self.send_json(
            {
                "type": "level",
                **self.level,
                "score": self.score,
                "max_power": self.slingshot.max_power,
                "colors": [self.ball.color],
                "names": [self.scope["user"].username],
            }
        )

    async def receive_json(self, content):
        start, end = content
        self.shoot(start, end)

    def shoot(self, start, end):
        if self.ball.is_stopped():
            self.slingshot.start(start, self.ball)
            if self.slingshot.release(end, self.ball):
                self.hits[0] += 1

    async def game_loop(self):
        while self.connected:
            for zone in self.zones:
                if zone.apply(self.ball, 1 / 60) == "WATER_HAZARD":
                    self.hits[0] += 1
            self.hole.apply_gravity(self.ball)
            update_space(self.space)
            if self.hole.is_ball_in(self.ball):
                self.score[0] += 1
                await self.send_json(
                    {"type": "scored", "player": 0, "score": self.score}
                )
                await asyncio.sleep(2)
                await self.load_level()
            await self.send_json(
                {
                    "type": "state",
                    "balls": [self.ball.pos],
                    "turn": 0,
                    "can_shoot": self.ball.is_stopped(),
                    "hits": self.hits,
                    "speeds": [int(self.ball.speed)],
                }
            )
            await asyncio.sleep(1 / 60)


class VersusConsumer(OnlineConsumer):
    async def connect(self):
        self.room_id = id(self)
        if not self.scope["user"].is_authenticated:
            await self.close()
            return
        self.username = self.scope["user"].username
        game = new_game(get_random_map_name(), [])
        game["connected"].add(self.username)
        games[self.room_id] = game
        await self.accept()
        await self.channel_layer.group_add(f"game_{self.room_id}", self.channel_name)
        await self.send_json(level_message(game))
        asyncio.create_task(self.game_loop())

    async def receive_json(self, content):
        self.player = player_to_act(games[self.room_id])
        await super().receive_json(content)
