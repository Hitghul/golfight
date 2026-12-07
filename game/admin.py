from django.contrib import admin

from .models import Map, Participation, Round, Session


@admin.register(Map)
class MapAdmin(admin.ModelAdmin):
    list_display = ("name", "json_file")


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("id", "player_list", "started_at", "ended_at")
    search_fields = ("players__username",)

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("players")

    @admin.display(description="players")
    def player_list(self, session):
        return " vs ".join(player.username for player in session.players.all())


@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    list_display = ("session", "player", "role")
    list_select_related = ("session", "player")
    list_filter = ("role",)


@admin.register(Round)
class RoundAdmin(admin.ModelAdmin):
    list_display = (
        "session",
        "round_number",
        "map",
        "winner",
        "strokes_j1",
        "strokes_j2",
    )
    list_select_related = ("session", "map", "winner")
    list_filter = ("map",)
    search_fields = ("winner__username",)
