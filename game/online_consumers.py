import asyncio
import math

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth.models import User
from django.utils import timezone

from game.engine.constants import FPS
from game.engine.hole import Hole
from game.engine.level_factory import build_versus_level
from game.engine.map_loader import inside_map, load_raw_map_data
from game.engine.physics import apply_terrain, create_space, update_space
from game.engine.slingshot import Slingshot
from game.engine.wall import Wall
from game.models import Map, Participation, Round, Session
from lobby.consumers import close_room, rooms

games = {}
MAX_WALL_LENGTH = 75


def new_game(map_name, names):
    level = load_raw_map_data(map_name)
    space = create_space()
    ball1, ball2, zones = build_versus_level(space, level)
    return {
        "level": level,
        "space": space,
        "balls": [ball1, ball2],
        "holes": [Hole(-1000, -1000), Hole(-1000, -1000)],
        "traps": [],
        "shots": 0,
        "map": map_name,
        "phase": "placement",
        "step": 0,
        "zones": zones,
        "slingshot": Slingshot(),
        "turn": 0,
        "hits": [0, 0],
        "score": [0, 0],
        "connected": set(),
        "winner": None,
        "votes": set(),
        "session": None,
        "users": [],
        "names": names,
    }


@database_sync_to_async
def open_session(names):
    users = [User.objects.get(username=name) for name in names]
    session = Session.objects.create()
    Participation.objects.create(player=users[0], session=session, role="J1")
    Participation.objects.create(player=users[1], session=session, role="J2")
    return session, users


@database_sync_to_async
def save_round(game, player):
    if game["session"] is None:
        return
    Round.objects.create(
        session=game["session"],
        map=Map.objects.get(json_file=game["map"]),
        winner=game["users"][player],
        round_number=Round.objects.filter(session=game["session"]).count() + 1,
        strokes_j1=game["hits"][0],
        strokes_j2=game["hits"][1],
    )


@database_sync_to_async
def close_session(game):
    if game is None or game["session"] is None:
        return
    game["session"].ended_at = timezone.now()
    game["session"].save()


def level_message(game):
    return {
        "type": "level",
        **game["level"],
        "score": game["score"],
        "max_power": game["slingshot"].max_power,
        "colors": [ball.color for ball in game["balls"]],
        "names": game["names"],
        "winner": game["winner"],
    }


def player_to_act(game):
    if game["phase"] == "placement":
        return game["step"] // 2
    if game["phase"] == "trap":
        return 1 - game["turn"]
    return game["turn"]


def is_remove_round(game):
    round_number = game["shots"] // 2
    return round_number % 2 == 1


class OnlineConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.username = self.scope["user"].username
        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]
        if self.room_id not in rooms:
            await self.close()
            return

        room = rooms[self.room_id]
        if self.username not in room["players"]:
            await self.close()
            return

        self.player = room["players"].index(self.username)
        await self.accept()
        await self.channel_layer.group_add(f"game_{self.room_id}", self.channel_name)
        game = games.get(self.room_id)
        if game is None:
            game = new_game(room["map"], room["players"])
            games[self.room_id] = game
            asyncio.create_task(self.game_loop())
            game["session"], game["users"] = await open_session(room["players"])
        game["connected"].add(self.username)
        await self.send_json(level_message(game))
        await self.send_json({"type": "you", "player": self.player})

    async def game_loop(self):
        while self.room_id in games:
            game = games[self.room_id]
            for player, ball in enumerate(game["balls"]):
                game["hits"][player] += apply_terrain(
                    ball, game["holes"][player], game["zones"]
                )
            update_space(game["space"])
            if game["winner"] is None:
                for player, ball in enumerate(game["balls"]):
                    if game["holes"][player].is_ball_in(ball):
                        game["winner"] = player
                        game["score"][player] += 1
                        await save_round(game, player)
                        await self.channel_layer.group_send(
                            f"game_{self.room_id}",
                            {
                                "type": "game.send",
                                "data": {
                                    "type": "scored",
                                    "player": player,
                                    "score": game["score"],
                                },
                            },
                        )
                        break
            if game["phase"] == "moving" and all(
                ball.is_stopped() for ball in game["balls"]
            ):
                game["phase"] = "trap"
            state = {
                "type": "state",
                "balls": [ball.pos for ball in game["balls"]],
                "turn": game["turn"],
                "can_shoot": game["balls"][game["turn"]].is_stopped(),
                "hits": game["hits"],
                "phase": game["phase"],
                "step": game["step"],
                "actor": player_to_act(game),
                "holes": [hole.pos for hole in game["holes"]],
                "traps": [[*wall.p1, *wall.p2] for wall in game["traps"]],
                "remove_round": is_remove_round(game),
                "speeds": [int(ball.speed) for ball in game["balls"]],
                "waiting": len(game["connected"]) < len(game["names"]),
            }
            await self.channel_layer.group_send(
                f"game_{self.room_id}", {"type": "game.send", "data": state}
            )
            await asyncio.sleep(1 / FPS)

    async def receive_json(self, content):
        if "vote" in content:
            await self.vote(content["vote"])
            return
        game = games[self.room_id]
        if game["winner"] is not None:
            return
        if player_to_act(game) != self.player:
            return
        if game["phase"] == "placement" and "place" in content:
            self.place(game, tuple(content["place"]))
            return
        if game["phase"] == "trap" and isinstance(content, dict):
            self.trap(game, content)
            return
        if game["phase"] != "shoot" or isinstance(content, dict):
            return
        start, end = content
        ball = game["balls"][self.player]
        if ball.is_stopped():
            game["slingshot"].start(start, ball)
            if game["slingshot"].release(end, ball):
                game["hits"][self.player] += 1
                game["turn"] = (game["turn"] + 1) % 2
                game["phase"] = "moving"
                game["shots"] += 1

    def place(self, game, pos):
        if not inside_map(pos, game["level"]["walls"], margin=25):
            return
        if any(
            zone.zone_type == "water" and zone.contains(pos) for zone in game["zones"]
        ):
            return
        opponent = 1 - self.player
        if game["step"] % 2 == 0:
            game["balls"][opponent].body.position = pos
            game["balls"][opponent].last_safe_pos = pos
        else:
            game["holes"][opponent].pos = pos
        game["step"] += 1
        if game["step"] == 4:
            game["phase"] = "trap"

    def trap(self, game, content):
        if "add_wall" in content and not is_remove_round(game):
            x1, y1, x2, y2 = content["add_wall"]
            length = math.hypot(x2 - x1, y2 - y1)
            if length > MAX_WALL_LENGTH:
                x2 = x1 + (x2 - x1) * MAX_WALL_LENGTH / length
                y2 = y1 + (y2 - y1) * MAX_WALL_LENGTH / length
            walls = game["level"]["walls"]
            if length < 10 or not (
                inside_map((x1, y1), walls) and inside_map((x2, y2), walls)
            ):
                return
            game["traps"].append(Wall(game["space"], (x1, y1), (x2, y2)))
            game["phase"] = "shoot"
        if "remove_wall" in content and is_remove_round(game):
            wall = game["traps"].pop(content["remove_wall"])
            game["space"].remove(wall.body, wall.shape)
            game["phase"] = "shoot"
        if "skip" in content:
            game["phase"] = "shoot"

    async def disconnect(self, code):
        await self.channel_layer.group_discard(
            f"game_{self.room_id}", self.channel_name
        )
        game = games.get(self.room_id)
        if game is None or self.username not in game["connected"]:
            return
        if self.room_id not in rooms:
            await self.end_session()
            return
        game["connected"].discard(self.username)
        asyncio.create_task(self.forfeit())

    async def forfeit(self):
        await asyncio.sleep(30)
        game = games.get(self.room_id)
        if game is None or self.username in game["connected"]:
            return
        if game["winner"] is None:
            game["winner"] = 1 - self.player
            game["score"][game["winner"]] += 1
            await save_round(game, game["winner"])
        await self.channel_layer.group_send(
            f"game_{self.room_id}",
            {"type": "game.send", "data": {"type": "forfeit"}},
        )
        await self.end_session()

    async def game_send(self, event):
        await self.send_json(event["data"])

    async def vote(self, choice):
        game = games[self.room_id]
        if game["winner"] is None:
            return
        if choice == "replay":
            game["votes"].add(self.username)
            if game["votes"] == game["connected"]:
                await self.new_round()
        elif choice == "quit":
            await self.end_session()

    async def end_session(self):
        close_room(self.room_id)
        game = games.pop(self.room_id, None)
        await close_session(game)
        await self.channel_layer.group_send(
            f"game_{self.room_id}",
            {"type": "game.send", "data": {"type": "quit"}},
        )

    async def new_round(self):
        old = games[self.room_id]
        game = new_game(old["map"], old["names"])
        game["score"] = old["score"]
        game["connected"] = old["connected"]
        game["session"] = old["session"]
        game["users"] = old["users"]
        games[self.room_id] = game
        await self.channel_layer.group_send(
            f"game_{self.room_id}",
            {"type": "game.send", "data": level_message(game)},
        )
