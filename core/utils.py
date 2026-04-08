from .models import Team, Match, Group
from datetime import timedelta, datetime
from django.utils import timezone
from itertools import combinations
from collections import defaultdict


def assign_team_to_group(team):
    """
    Assigne automatiquement une équipe à une poule.
    Chaque poule contient 5 équipes maximum.
    """
    groups = ['A', 'B', 'C', 'D']
    
    for group_letter in groups:
        teams_in_group = Team.objects.filter(group=group_letter).count()
        if teams_in_group < 5:
            team.group = group_letter
            team.save()
            return group_letter
    
    # Si toutes les poules sont pleines, ajouter à la première
    team.group = 'A'
    team.save()
    return 'A'


def generate_group_matches():
    """
    Génère tous les matchs pour la phase de poules.
    Chaque équipe affronte les 4 autres équipes de sa poule.
    """
    groups = ['A', 'B', 'C', 'D']
    matches_created = 0
    
    for group_letter in groups:
        teams = Team.objects.filter(group=group_letter).all()
        
        if len(teams) < 2:
            continue
        
        # Créer tous les matchs possibles (combinaisons de 2 équipes)
        for team_a, team_b in combinations(teams, 2):
            # Vérifier que le match n'existe pas déjà
            match_exists = Match.objects.filter(
                team_a=team_a, team_b=team_b
            ).exists() or Match.objects.filter(
                team_a=team_b, team_b=team_a
            ).exists()
            
            if not match_exists:
                # Créer un match (la date peut être définie ultérieurement)
                match = Match.objects.create(
                    team_a=team_a,
                    team_b=team_b,
                    date=timezone.now() + timedelta(days=1),
                    status='upcoming'
                )
                matches_created += 1
    
    return matches_created


def get_standings_by_group():
    """
    Retourne le classement par poule.
    """
    from django.db.models import Q
    
    standings = {}
    groups = ['A', 'B', 'C', 'D']
    
    for group_letter in groups:
        teams = Team.objects.filter(group=group_letter).all()
        group_standings = []
        
        for team in teams:
            # Calculer les stats du groupe uniquement
            played = wins = draws = losses = gf = ga = 0
            
            matches = Match.objects.filter(
                status='finished'
            ).filter(
                Q(team_a=team, team_a__group=group_letter) | 
                Q(team_b=team, team_b__group=group_letter)
            )
            
            for match in matches:
                played += 1
                if match.team_a == team:
                    goals_for = match.score_a or 0
                    goals_against = match.score_b or 0
                else:
                    goals_for = match.score_b or 0
                    goals_against = match.score_a or 0
                
                gf += goals_for
                ga += goals_against
                
                if goals_for > goals_against:
                    wins += 1
                elif goals_for == goals_against:
                    draws += 1
                else:
                    losses += 1
            
            points = wins * 3 + draws
            
            group_standings.append({
                'team': team,
                'played': played,
                'wins': wins,
                'draws': draws,
                'losses': losses,
                'goalsFor': gf,
                'goalsAgainst': ga,
                'goal_diff': gf - ga,
                'points': points,
            })
        
        # Trier par points, différence de buts, puis buts marqués
        group_standings.sort(
            key=lambda x: (-x['points'], -x['goal_diff'], -x['goalsFor'])
        )
        
        standings[group_letter] = group_standings
    
    return standings

def update_standings_after_match(match):
    """
    Met à jour les stats des équipes et des joueurs après un match
    """
    from .models import Player
    
    # Mettre à jour les stats de base des équipes
    team_a = match.team_a
    team_b = match.team_b
    score_a = match.score_a
    score_b = match.score_b
    
    # Mettre à jour les matchs joués
    team_a.played += 1
    team_b.played += 1
    
    # Mettre à jour les scores
    team_a.goals_for += score_a
    team_a.goals_against += score_b
    
    team_b.goals_for += score_b
    team_b.goals_against += score_a
    
    # Déterminer le résultat
    if score_a > score_b:
        team_a.wins += 1
        team_a.points += 3
        team_b.losses += 1
    elif score_a < score_b:
        team_b.wins += 1
        team_b.points += 3
        team_a.losses += 1
    else:  # Score égal
        team_a.draws += 1
        team_a.points += 1
        team_b.draws += 1
        team_b.points += 1
    
    # Sauvegarder les équipes
    team_a.save()
    team_b.save()
    
    # Mettre à jour les stats des joueurs basé sur les événements
    events = match.events.all()
    
    for event in events:
        if event.player:
            player = event.player

            if event.type == 'goal':
                player.goals += 1
            elif event.type == 'yellow_card':
                player.yellow_cards += 1
            elif event.type == 'red_card':
                player.red_cards += 1

            player.save()

        if hasattr(event, 'assistant') and event.assistant:
            assister = event.assistant
            assister.assists += 1
            assister.save()


def group_matches_by_week(matches=None):
    """
    Groupe les matchs par semaine.
    Retourne une liste de dictionnaires avec:
    - week_number: Numéro de la semaine
    - week_start: Date du lundi de la semaine
    - week_end: Date du dimanche de la semaine
    - matches: Liste des matchs de cette semaine
    """
    if matches is None:
        matches = Match.objects.all().order_by('date')
    else:
        matches = matches.order_by('date')
    
    weeks_dict = defaultdict(list)
    week_info = {}
    
    for match in matches:
        # Obtenir le lundi de cette semaine
        match_date = match.date.date()
        week_start = match_date - timedelta(days=match_date.weekday())
        week_end = week_start + timedelta(days=6)
        week_number = match_date.isocalendar()[1]  # Numéro de semaine ISO
        year = match_date.isocalendar()[0]
        
        week_key = f"{year}-W{week_number:02d}"
        
        weeks_dict[week_key].append(match)
        
        if week_key not in week_info:
            week_info[week_key] = {
                'week_number': week_number,
                'week_start': week_start,
                'week_end': week_end,
                'year': year,
            }
    
    # Convertir en liste triée
    result = []
    for week_key in sorted(weeks_dict.keys()):
        info = week_info[week_key]
        result.append({
            'week_key': week_key,
            'week_number': info['week_number'],
            'week_start': info['week_start'],
            'week_end': info['week_end'],
            'year': info['year'],
            'matches': weeks_dict[week_key],
        })
    
    return result