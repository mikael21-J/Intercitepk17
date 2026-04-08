from django.core.management.base import BaseCommand
from core.utils import generate_group_matches


class Command(BaseCommand):
    help = 'Génère automatiquement tous les matchs de la phase de poules'

    def handle(self, *args, **options):
        self.stdout.write('Génération des matchs de poule...')
        matches_created = generate_group_matches()
        self.stdout.write(
            self.style.SUCCESS(
                f'✓ {matches_created} matchs ont été créés avec succès !'
            )
        )
