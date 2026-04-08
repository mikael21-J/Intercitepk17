from django.core.management.base import BaseCommand
from core.models import Match, Team, Stadium
from datetime import datetime, timedelta
import pytz


class Command(BaseCommand):
    help = 'Génère un calendrier basique en respectant le schéma: Ven(1), Sam(1), Dim(2) par week-end.'

    def handle(self, *args, **options):
        tz = pytz.timezone('Africa/Douala')
        start = datetime(datetime.now().year, 4, 25, 16, 0, 0, tzinfo=tz)
        end = datetime(datetime.now().year, 6, 14, 23, 59, 59, tzinfo=tz)

        stadium, _ = Stadium.objects.get_or_create(name='FMSP Stadium', defaults={'city': 'Douala', 'capacity': 250})

        # simple round-robin placeholder across all teams (not respecting groups here)
        teams = list(Team.objects.all())
        if len(teams) < 2:
            self.stdout.write(self.style.ERROR('Pas assez d\'équipes pour générer des matchs.'))
            return

        # create a simple schedule iterating through weekends
        current = start
        # ensure current is a Friday
        while current.weekday() != 4:
            current += timedelta(days=1)

        # iterate weekends
        i = 0
        while current <= end and i < 500:
            # Friday: 1 match at 18:00
            friday_time = current.replace(hour=18, minute=0)
            saturday = current + timedelta(days=1)
            sat_time = saturday.replace(hour=16, minute=0)
            sunday = current + timedelta(days=2)
            sun_time1 = sunday.replace(hour=14, minute=0)
            sun_time2 = sunday.replace(hour=17, minute=0)

            slots = [friday_time, sat_time, sun_time1, sun_time2]

            for slot in slots:
                a = teams[(i*2) % len(teams)]
                b = teams[(i*2+1) % len(teams)]
                Match.objects.create(date=slot, team_a=a, team_b=b, stadium=stadium)
                i += 1
            current += timedelta(days=7)

        self.stdout.write(self.style.SUCCESS('Calendrier généré (approximatif).'))
