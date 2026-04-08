"""
Signaux Django pour automatiser la génération des matchs
Quand une poule a 5 équipes, les matchs se génèrent automatiquement
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from itertools import combinations
from .models import Team, Match, Stadium


@receiver(post_save, sender=Team)
def auto_generate_group_matches(sender, instance, created, **kwargs):
    """
    Signal déclenché après l'enregistrement d'une équipe.
    Génère les matchs d'une poule dès que tous les 5 équipes sont présentes.
    """
    
    # Vérifier seulement si une équipe a été créée (pas modifiée)
    if not created:
        return
    
    # Vérifier seulement si l'équipe a une poule
    if not instance.group:
        return
    
    group_letter = instance.group
    
    # Compter les équipes dans cette poule
    teams_in_group = Team.objects.filter(group=group_letter)
    count = teams_in_group.count()
    
    # Afficher la progression
    print(f"📍 Poule {group_letter}: {count}/5 équipes enregistrées")
    
    # Si la poule n'a pas exactement 5 équipes, attendre
    if count != 5:
        return
    
    # Vérifier si les matchs de cette poule ont déjà été générés
    # (pour éviter les doublons si on ajoute une équipe plus tard)
    teams_list = list(teams_in_group)
    
    # Créer tous les matchs possibles (round-robin: chaque équipe affronte les 4 autres)
    matches_created = 0
    
    for team_a, team_b in combinations(teams_list, 2):
        # Vérifier que le match n'existe pas déjà (très important pour éviter doublons)
        match_exists = Match.objects.filter(
            team_a=team_a, team_b=team_b
        ).exists() or Match.objects.filter(
            team_a=team_b, team_b=team_a
        ).exists()
        
        if match_exists:
            continue
        
        # Générer une date pour le match
        # Les matchs de poule commencent le 25 avril 2026
        match_date = get_match_date_for_group(group_letter, matches_created)
        
        # Créer le match
        try:
            match = Match.objects.create(
                team_a=team_a,
                team_b=team_b,
                date=match_date,
                status='upcoming'
            )
            matches_created += 1
        except Exception as e:
            print(f"⚠️  Erreur lors de la création du match: {e}")
            continue
    
    # Afficher le résultat seulement si des matchs ont été créés
    if matches_created > 0:
        print(f"\n✅ GÉNÉRATION AUTOMATIQUE DES MATCHS")
        print(f"📅 Poule {group_letter} complétée!")
        print(f"🎯 {matches_created} matchs créés")
        print(f"⚽ Équipes: {', '.join([t.name for t in teams_list])}\n")
    else:
        print(f"ℹ️  Poule {group_letter}: Tous les matchs existent déjà\n")


def get_match_date_for_group(group_letter, match_index):
    """
    Génère une date appropriée pour un match de poule.
    
    Planification:
    - Semaine 1: Poule A et B (Ven 1, Sam 1)
    - Semaine 2: Poule C et D (Ven 1, Sam 1)
    - Semaine 3: Poule A et B (Ven 1, Sam 1)
    - Semaine 4: Poule C et D (Ven 1, Sam 1)
    """
    import pytz
    
    tz = pytz.timezone('Africa/Douala')
    
    # Date de début: 25 avril 2026 (vendredi)
    start_date = timezone.datetime(2026, 4, 25, 16, 0, 0, tzinfo=tz)
    
    # Groupes pairs (A, C) ou impairs (B, D)
    group_index = ord(group_letter) - ord('A')
    is_later_pair = group_index >= 2  # C et D commencent plus tard
    
    # Déterminer la semaine basée sur l'index du match
    # Chaque poule a 10 matchs (5 équipes en round-robin)
    # 2 matchs par jour (Ven + Sam) = 5 jours de matchs par poule
    week_offset = (match_index // 2) * 7  # Sauter une semaine à chaque 2 matchs
    if is_later_pair:
        week_offset += 7  # C et D commencent 1 semaine après
    
    # Jour du match (Ven ou Sam)
    day_offset = (match_index % 2) * 1  # 0 = Vendredi, 1 = Samedi
    
    # Heure du match
    if day_offset == 0:  # Vendredi
        hour = 16
    else:  # Samedi
        hour = 16
    
    match_date = start_date + timedelta(days=week_offset + day_offset)
    match_date = match_date.replace(hour=hour, minute=0)
    
    return match_date
