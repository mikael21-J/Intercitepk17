"""
Commande Django pour générer les matchs manquants des poules
"""

from django.core.management.base import BaseCommand
from core.models import Match, Team
from itertools import combinations
from core.signals import get_match_date_for_group


class Command(BaseCommand):
    help = 'Génère les matchs manquants pour les poules qui ont 5 équipes'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('\n🔧 Génération des matchs manquants...\n'))
        
        groups = ['A', 'B', 'C', 'D']
        total_created = 0
        
        for group_letter in groups:
            # Récupérer les équipes de la poule
            teams_in_group = Team.objects.filter(group=group_letter)
            team_count = teams_in_group.count()
            
            # Vérifier que la poule a 5 équipes
            if team_count < 5:
                self.stdout.write(
                    self.style.WARNING(f'⚠️  Poule {group_letter}: {team_count}/5 équipes (skip)'))
                continue
            
            # Compter les matchs existants
            existing_matches = Match.objects.filter(
                team_a__group=group_letter,
                team_b__group=group_letter
            ).count()
            
            if existing_matches > 0:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Poule {group_letter}: {existing_matches} matchs existants (skip)'))
                continue
            
            # Générer les matchs manquants
            teams_list = list(teams_in_group)
            matches_created = 0
            
            for team_a, team_b in combinations(teams_list, 2):
                # Vérifier que le match n'existe pas
                match_exists = Match.objects.filter(
                    team_a=team_a, team_b=team_b
                ).exists() or Match.objects.filter(
                    team_a=team_b, team_b=team_a
                ).exists()
                
                if match_exists:
                    continue
                
                # Générer la date
                match_date = get_match_date_for_group(group_letter, matches_created)
                
                # Créer le match
                match = Match.objects.create(
                    team_a=team_a,
                    team_b=team_b,
                    date=match_date,
                    status='upcoming'
                )
                matches_created += 1
            
            if matches_created > 0:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Poule {group_letter}: {matches_created} matchs créés'))
                total_created += matches_created
        
        self.stdout.write(
            self.style.SUCCESS(f'\n🎉 Total: {total_created} matchs créés!\n'))
