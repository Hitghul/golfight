from django.core.management.base import BaseCommand

from game.engine.map_loader import MAPS
from game.models import Map


class Command(BaseCommand):
    help = "Create the game maps if they do not exist."

    def handle(self, *args, **options):
        for json_file, name in MAPS.items():
            Map.objects.get_or_create(json_file=json_file, defaults={"name": name})
