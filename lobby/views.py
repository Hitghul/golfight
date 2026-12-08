from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from game.engine.map_loader import MAPS


@login_required
def lobby(request):
    return render(request, "lobby/lobby.html", {"maps": MAPS})
