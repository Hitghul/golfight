from django.core.management.base import BaseCommand

from game.models import Map


class Command(BaseCommand):
    help = "Create the game maps if they do not exist."

    def handle(self, *args, **options):
        maps = [
            ("Square", "map_square.json"),
            ("Triangle", "map_triangle.json"),
            ("Octagon", "map_octagon.json"),
            ("Hazards", "map_hazards.json"),
        ]
        for name, json_file in maps:
            Map.objects.get_or_create(json_file=json_file, defaults={"name": name})
