from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from core.models import Team, Match, Stadium
from datetime import datetime, timedelta


class Command(BaseCommand):
    help = "Crée un match entre deux équipes enregistrées." 

    def add_arguments(self, parser):
        parser.add_argument(
            "--team-a",
            type=int,
            help="ID de la première équipe (team_a). Si non fourni, la première équipe existante est utilisée.",
        )
        parser.add_argument(
            "--team-b",
            type=int,
            help="ID de la seconde équipe (team_b). Si non fourni, la deuxième équipe existante est utilisée.",
        )
        parser.add_argument(
            "--date",
            type=str,
            help="Date et heure du match (ISO 8601, ex: 2026-04-25T16:00). Si non fourni, utilise demain à 16:00.",
        )
        parser.add_argument(
            "--stadium",
            type=str,
            default="Stade Central",
            help="Nom du stade (sera créé si besoin).",
        )

    def handle(self, *args, **options):
        team_a_id = options.get("team_a")
        team_b_id = options.get("team_b")
        date_str = options.get("date")
        stadium_name = options.get("stadium")

        teams = list(Team.objects.all())
        if len(teams) < 2:
            raise CommandError("Il faut au moins 2 équipes enregistrées pour créer un match.")

        if team_a_id:
            try:
                team_a = Team.objects.get(pk=team_a_id)
            except Team.DoesNotExist:
                raise CommandError(f"Équipe A introuvable (id={team_a_id}).")
        else:
            team_a = teams[0]

        if team_b_id:
            try:
                team_b = Team.objects.get(pk=team_b_id)
            except Team.DoesNotExist:
                raise CommandError(f"Équipe B introuvable (id={team_b_id}).")
        else:
            # pick a different team than team_a
            team_b = next((t for t in teams if t.pk != team_a.pk), None)
            if not team_b:
                raise CommandError("Impossible de trouver une équipe B différente de l'équipe A.")

        if team_a.pk == team_b.pk:
            raise CommandError("Les équipes doivent être différentes.")

        if date_str:
            try:
                match_date = datetime.fromisoformat(date_str)
                # if no timezone provided, assume local
                if match_date.tzinfo is None:
                    match_date = timezone.make_aware(match_date, timezone.get_current_timezone())
            except ValueError as e:
                raise CommandError(f"Date invalide: {e}")
        else:
            # default to tomorrow at 16:00
            now = timezone.localtime()
            tomorrow = (now + timedelta(days=1)).replace(hour=16, minute=0, second=0, microsecond=0)
            match_date = tomorrow

        stadium, _ = Stadium.objects.get_or_create(
            name=stadium_name,
            defaults={"city": "Douala", "capacity": 5000},
        )

        match = Match.objects.create(
            date=match_date,
            team_a=team_a,
            team_b=team_b,
            stadium=stadium,
            status="upcoming",
        )

        self.stdout.write(self.style.SUCCESS(
            f"✅ Match créé : {team_a.name} vs {team_b.name} le {match_date.isoformat()} (id={match.pk})"
        ))
