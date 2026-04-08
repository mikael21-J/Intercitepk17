from django.utils import timezone
from core.models import Team, Match

def run():
    """Créer quelques matchs de test"""
    try:
        team_a = Team.objects.get(name="FC Douala")
        team_b = Team.objects.get(name="Canon")
        team_c = Team.objects.get(name="Aigle FC")
        team_d = Team.objects.get(name="PWD Bamenda")
    except Team.DoesNotExist as e:
        print("❌ Une équipe n'existe pas:", e)
        return

    Match.objects.create(
        team_a=team_a,
        team_b=team_b,
        date=timezone.datetime(2026, 4, 25, 16, 0),
        status="scheduled"
    )
    Match.objects.create(
        team_a=team_c,
        team_b=team_d,
        date=timezone.datetime(2026, 4, 26, 16, 0),
        status="scheduled"
    )

    print("✅ Matchs ajoutés avec succès !")
