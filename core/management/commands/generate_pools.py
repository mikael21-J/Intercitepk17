from django.core.management.base import BaseCommand
from core.models import Team, Group
import random


class Command(BaseCommand):
    help = 'Génère automatiquement 4 poules de 5 équipes (tirage aléatoire)'

    def handle(self, *args, **options):
        teams = list(Team.objects.all())
        if len(teams) < 20:
            self.stdout.write(self.style.ERROR('Il faut au moins 20 équipes dans la base.'))
            return

        random.shuffle(teams)
        # clear existing groups
        Group.objects.all().delete()

        for i in range(4):
            g = Group.objects.create(name=f'Poule {chr(65+i)}')
            slice_start = i * 5
            g.teams.set(teams[slice_start:slice_start+5])
            g.save()
            self.stdout.write(self.style.SUCCESS(f'Créée {g.name} avec 5 équipes.'))
