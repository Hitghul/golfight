from django.urls import path

from .consumers import GameConsumer, VersusConsumer
from .online_consumers import OnlineConsumer

websocket_urlpatterns = [
    path("ws", GameConsumer.as_asgi()),
    path("ws/versus", VersusConsumer.as_asgi()),
    path("ws/online/<int:room_id>", OnlineConsumer.as_asgi()),
]
