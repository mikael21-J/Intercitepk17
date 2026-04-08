from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden, JsonResponse
from django.urls import reverse
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Q, Sum
from .models import Team, Player, Match, MatchLiveState, Event, CompetitionInfo, Stadium, GalleryImage, GalleryVideo, News, Publication, FinalistTeam, FinalMatch, FinalMatchLiveState, FinalMatchEvent
from .forms import TeamRegistrationForm, MatchScheduleForm
from .player_forms import PlayerRegistrationForm
from .utils import assign_team_to_group, get_standings_by_group, update_standings_after_match, group_matches_by_week
from .pdf_generator import download_regulations_pdf, download_registration_policy_pdf

# DRF imports
from rest_framework import viewsets
from .serializers import TeamSerializer, PlayerSerializer, MatchSerializer


FINALISTS_MAX_COUNT = 16
FINAL_MATCH_ROUND_ORDER = {
    'playoff': 0,
    'round_of_16': 1,
    'quarter_final': 2,
    'semi_final': 3,
    'third_place': 4,
    'final': 5,
}


def sort_final_matches(matches):
    return sorted(
        matches,
        key=lambda match: (
            FINAL_MATCH_ROUND_ORDER.get(getattr(match, 'round', ''), 99),
            match.date,
            match.pk,
        ),
    )


def build_final_matches_by_round(matches):
    grouped_matches = []
    current_round = None

    for match in sort_final_matches(matches):
        if match.round != current_round:
            grouped_matches.append({
                'round_key': match.round,
                'round_label': match.get_round_display(),
                'matches': [],
            })
            current_round = match.round
        grouped_matches[-1]['matches'].append(match)

    return grouped_matches


def get_match_elapsed_seconds(match, live_state=None):
    """Return the match timer in seconds, prioritizing the latest event minute."""
    latest_event = match.events.order_by('-minute', '-created_at').first()
    if latest_event:
        return max(latest_event.minute, 0) * 60

    if live_state is None:
        live_state = getattr(match, 'live_state', None)

    if not live_state:
        return 0

    elapsed_time = live_state.elapsed_time or 0
    if live_state.is_running and live_state.started_at:
        elapsed_time += int((timezone.now() - live_state.started_at).total_seconds())
    return max(elapsed_time, 0)


def get_match_elapsed_minute(match, live_state=None):
    return get_match_elapsed_seconds(match, live_state) // 60


def get_final_match_elapsed_seconds(final_match, live_state=None):
    """Return the final match timer in seconds, prioritizing the latest event minute."""
    latest_event = final_match.events.order_by('-minute', '-created_at').first()
    if latest_event:
        return max(latest_event.minute, 0) * 60

    if live_state is None:
        live_state = getattr(final_match, 'live_state', None)

    if not live_state:
        return 0

    elapsed_time = live_state.elapsed_time or 0
    if live_state.is_running and live_state.started_at:
        elapsed_time += int((timezone.now() - live_state.started_at).total_seconds())
    return max(elapsed_time, 0)


def get_final_match_elapsed_minute(final_match, live_state=None):
    return get_final_match_elapsed_seconds(final_match, live_state) // 60


def home(request):
    # fetch competition info or use default
    info = CompetitionInfo.objects.first()
    if info:
        start_date_str = info.start_date.strftime('%d %B')
        end_date_str = info.end_date.strftime('%d %B')
        location = info.location
        comp_name = info.name
        teams_count = info.teams_count
        # countdown target
        target = datetime.combine(info.start_date, datetime.min.time())
    else:
        comp_name = 'Intercite de PK17'
        start_date_str = '25 Avril'
        end_date_str = '14 Juin'
        location = 'Douala (PK17), Cameroun'
        teams_count = Team.objects.count()
        year = datetime.now().year
        target = datetime(year, 4, 25, 18, 0, 0)
        if datetime.now() > target:
            target = datetime(year + 1, 4, 25, 18, 0, 0)

    now_for_countdown = timezone.now()
    if timezone.is_naive(target):
        target = timezone.make_aware(target, timezone.get_current_timezone())
    countdown_diff = target - now_for_countdown
    countdown_total_seconds = max(int(countdown_diff.total_seconds()), 0)
    countdown_days = countdown_total_seconds // 86400
    countdown_hours = (countdown_total_seconds % 86400) // 3600
    countdown_minutes = (countdown_total_seconds % 3600) // 60
    countdown_seconds = countdown_total_seconds % 60

    context = {
        'competition_info': info,
        'competition_name': comp_name,
        'start_date': start_date_str,
        'end_date': end_date_str,
        'teams_count': teams_count,
        'location': location,
        'countdown_target': target.isoformat(),
        'countdown_target_ms': int(target.timestamp() * 1000),
        'countdown_days': countdown_days,
        'countdown_hours': countdown_hours,
        'countdown_minutes': countdown_minutes,
        'countdown_seconds': countdown_seconds,
        'recent_result': {
            'winner': 'Nouveau Quartier',
            'runner_up': 'Velodrome City',
            'score': '2-1',
            'summary': "Compétition dynamique ayant révélé de jeunes talents de Douala.",
        },
        'founder': {
            'name': 'La Lecture',
            'title': 'Président fondateur',
            'profile': "Étudiant à l'École Nationale Supérieure Polytechnique de Douala",
            'objective': 'Promouvoir le football local et révéler les talents de PK17.',
        }
    }
    return render(request, 'home.html', context)


def team_list(request):
    teams = Team.objects.all()
    return render(request, 'team_list.html', {'teams': teams})


def registration_policy(request):
    info = CompetitionInfo.objects.first()
    competition_name = info.name if info else 'Intercite de PK17'
    whatsapp_numbers = ['687627884', '698324589']
    whatsapp_message = "Je souhaite inscrire mon équipe au tournoi Intercité de PK17"

    context = {
        'competition_info': info,
        'competition_name': competition_name,
        'whatsapp_numbers': whatsapp_numbers,
        'whatsapp_message': whatsapp_message,
    }
    return render(request, 'registration_policy.html', context)


def team_detail(request, pk):
    team = get_object_or_404(Team, pk=pk)
    return render(request, 'team_detail.html', {'team': team})


def player_detail(request, pk):
    player = get_object_or_404(Player, pk=pk)
    return render(request, 'player_detail.html', {'player': player})


def match_list(request):
    # Récupérer les paramètres de filtrage
    phase = request.GET.get('phase', 'groups')  # 'groups' ou 'knockout'
    group = request.GET.get('group', 'A')  # 'A', 'B', 'C', 'D'
    
    # Filtrer les matchs selon la phase
    if phase == 'groups':
        # Matchs de phase de groupes (filtrés par poule)
        matches = Match.objects.filter(
            team_a__group=group,
            team_b__group=group
        ).order_by('date')
        standings = get_standings_by_group()
        current_standings = standings.get(group, [])
        final_matches = []
    else:
        # Matchs de phase éliminatoire (matchs finals)
        matches = sort_final_matches(FinalMatch.objects.all())
        current_standings = []
        final_matches = build_final_matches_by_round(matches)
    
    context = {
        'matches': matches,
        'phase': phase,
        'current_group': group,
        'teams': current_standings,
        'groups': ['A', 'B', 'C', 'D'],
        'final_matches': final_matches if phase == 'knockout' else [],
    }
    return render(request, 'match_list.html', context)


def classification(request):
    # compute teams stats from finished matches
    standings = get_standings_by_group()
    return render(request, 'classification.html', {'standings': standings})


@login_required(login_url='admin_login')
def register_team(request):
    """Vue pour enregistrer une nouvelle équipe"""
    # Vérifier le nombre d'équipes enregistrées
    info = CompetitionInfo.objects.first()
    max_teams = info.teams_count if info else 20
    current_teams = Team.objects.count()
    
    if request.method == 'POST':
        # Vérifier si on a atteint le maximum
        if current_teams >= max_teams:
            messages.error(
                request,
                f'Désolé, le tournoi est complet avec {max_teams} équipes. Aucune nouvelle inscription n\'est possible.'
            )
            return redirect('team_list')
        
        form = TeamRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            team = form.save()
            messages.success(
                request, 
                f'L équipe "{team.name}" a été enregistrée dans la poule {team.group}. Tous les 4 premiers de cette poule seront qualifiés pour les huitièmes de finale.'
            )
            return redirect('classification')
    else:
        form = TeamRegistrationForm()
        teams_left = max_teams - current_teams
    
    context = {
        'form': form,
        'max_teams': max_teams,
        'current_teams': current_teams,
        'teams_left': max_teams - current_teams,
        'is_full': current_teams >= max_teams
    }
    return render(request, 'register_team.html', context)


def statistics(request):
    players = Player.objects.all()
    best_scorer = players.order_by('-goals').first()
    best_passer = players.order_by('-assists').first()
    total_goals = players.aggregate(Sum('goals'))['goals__sum'] or 0
    yellow = players.aggregate(Sum('yellow_cards'))['yellow_cards__sum'] or 0
    red = players.aggregate(Sum('red_cards'))['red_cards__sum'] or 0
    total_cards = yellow + red
    # best keeper placeholder (highest minutes?lowest goals conceded if tracked)
    best_keeper = None
    stats = {
        'best_scorer': best_scorer,
        'best_passer': best_passer,
        'best_keeper': best_keeper,
        'total_goals': total_goals,
        'total_cards': total_cards,
        'avg_goals_per_match': None,
    }
    return render(request, 'statistics.html', stats)


# API viewsets
class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer


class PlayerViewSet(viewsets.ModelViewSet):
    queryset = Player.objects.all()
    serializer_class = PlayerSerializer


class MatchViewSet(viewsets.ModelViewSet):
    queryset = Match.objects.all()
    serializer_class = MatchSerializer


def news_list(request):
    # allow optional category filter via query parameter
    qs = News.objects.order_by('-created_at')
    cat = request.GET.get('category')
    if cat:
        qs = qs.filter(category=cat)
    return render(request, 'news_list.html', {'news': qs})


def news_detail(request, pk):
    item = get_object_or_404(News, pk=pk)
    if item.match_id:
        item.match_detail_url = reverse('match_live_view', args=[item.match_id])
    return render(request, 'news_detail.html', {'news': item})


def regulations(request):
    # static page; could load from database or file
    info = CompetitionInfo.objects.first()
    return render(request, 'regulations.html', {'competition_info': info})


def matches_overview(request):
    group_matches = list(
        Match.objects.select_related('team_a', 'team_b', 'stadium').prefetch_related('events')
    )
    final_matches = list(
        FinalMatch.objects.select_related('team_a', 'team_b', 'stadium').prefetch_related('events')
    )

    for match in group_matches:
        match.detail_url = reverse('match_live_view', args=[match.pk])
        match.phase_label = f"Poule {match.team_a.group}" if match.team_a.group and match.team_a.group == match.team_b.group else 'Phase de groupes'

    for match in final_matches:
        match.detail_url = None
        match.phase_label = match.get_round_display()

    all_matches = group_matches + final_matches
    live_matches = sorted(
        [match for match in all_matches if match.status in ['live', 'paused']],
        key=lambda match: match.date,
    )
    finished_matches = sorted(
        [match for match in all_matches if match.status == 'finished'],
        key=lambda match: match.date,
        reverse=True,
    )
    upcoming_matches = sorted(
        [match for match in all_matches if match.status == 'upcoming'],
        key=lambda match: match.date,
    )

    context = {
        'featured_match': (live_matches[0] if live_matches else None) or (upcoming_matches[0] if upcoming_matches else None) or (finished_matches[0] if finished_matches else None),
        'live_matches': live_matches,
        'finished_matches': finished_matches,
        'upcoming_matches': upcoming_matches,
        'matches_count': len(all_matches),
        'live_count': len(live_matches),
        'finished_count': len(finished_matches),
        'upcoming_count': len(upcoming_matches),
    }
    return render(request, 'gallery.html', context)


def gallery(request):
    return matches_overview(request)


@login_required(login_url='admin_login')
def admin_dashboard(request):
    """Tableau de bord administrateur (géré en front-end React)."""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')

    # NOTE: La logique de connexion est gérée côté serveur via le formulaire d'authentification.
    #       Cette vue expose simplement le point d'entrée de l'application.

    # Statistiques (peuvent être utilisées ensuite via API si besoin)
    total_teams = Team.objects.count()
    total_players = Player.objects.count()
    total_matches = Match.objects.count()
    finished_matches = Match.objects.filter(status='finished').count()
    live_matches = Match.objects.filter(status='live').count()
    completed_matches = finished_matches
    
    # Progression du tournoi
    tournament_progress = int((completed_matches / total_matches * 100)) if total_matches > 0 else 0
    
    # Matchs groupés par semaine
    all_matches = Match.objects.prefetch_related('team_a', 'team_b', 'stadium').order_by('date')
    weeks = group_matches_by_week(all_matches)
    
    # Matchs récents (TERMINÉS seulement)
    recent_matches = Match.objects.filter(status='finished').order_by('-date')[:10]
    
    context = {
        'total_teams': total_teams,
        'total_players': total_players,
        'total_matches': total_matches,
        'finished_matches': finished_matches,
        'live_matches': live_matches,
        'completed_matches': completed_matches,
        'tournament_progress': tournament_progress,
        'recent_matches': recent_matches,
        'weeks': weeks,
    }
    return render(request, 'admin_dashboard.html', context)


@login_required(login_url='admin_login')
def api_dashboard_data(request):
    """API pour récupérer les données du tableau de bord en temps réel (admin)"""
    if not request.user.is_staff:
        return JsonResponse({'error': 'Forbidden'}, status=403)
    
    # Statistiques en temps réel
    total_teams = Team.objects.count()
    total_players = Player.objects.count()
    total_matches = Match.objects.count()
    finished_matches = Match.objects.filter(status='finished').count()
    live_matches = Match.objects.filter(status='live').count()
    upcoming_matches = Match.objects.filter(status='upcoming').count()
    completed_matches = finished_matches
    
    # Progression du tournoi
    tournament_progress = int((completed_matches / total_matches * 100)) if total_matches > 0 else 0
    
    # Matchs à venir (aujourd'hui + futur)
    now = timezone.now()
    upcoming = []
    for match in Match.objects.filter(date__gte=now).order_by('date'):
        match_data = {
            'id': match.pk,
            'team_a': {
                'name': match.team_a.name,
                'logo': match.team_a.logo.url if match.team_a.logo else None,
            },
            'team_b': {
                'name': match.team_b.name,
                'logo': match.team_b.logo.url if match.team_b.logo else None,
            },
            'date': match.date.strftime('%d/%m %H:%M'),
            'stadium': match.stadium.name if match.stadium else 'À définir',
            'status': match.status,
            'score_a': match.score_a,
            'score_b': match.score_b,
            'period': None,  # Simplifié pour cette version
        }
        upcoming.append(match_data)
    
    # Matchs récents
    recent_matches = []
    for match in Match.objects.all().order_by('-date')[:5]:
        match_data = {
            'id': match.pk,
            'team_a': match.team_a.name,
            'team_b': match.team_b.name,
            'date': match.date.strftime('%d/%m %H:%M'),
            'status': match.status,
            'score_a': match.score_a,
            'score_b': match.score_b,
        }
        recent_matches.append(match_data)
    
    # Liste des équipes (pour l'admin, utile pour créer des matchs)
    teams = []
    for team in Team.objects.all().order_by('name'):
        teams.append({
            'id': team.pk,
            'name': team.name,
            'group': team.group,
        })

    data = {
        'stats': {
            'total_teams': total_teams,
            'total_players': total_players,
            'total_matches': total_matches,
            'finished_matches': finished_matches,
            'live_matches': live_matches,
            'upcoming_matches': upcoming_matches,
            'tournament_progress': tournament_progress,
        },
        'teams': teams,
        'matches': upcoming,
        'recent_matches': recent_matches,
    }
    
    return JsonResponse(data)


def api_dashboard_create_match(request):
    """API pour créer un match (admin)."""
    if not request.user.is_authenticated or not request.user.is_staff:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    team_a_id = request.POST.get('team_a')
    team_b_id = request.POST.get('team_b')
    date_str = request.POST.get('date')
    stadium_name = request.POST.get('stadium') or 'Stade Central'

    # Validation minimale
    if not team_a_id or not team_b_id:
        return JsonResponse({'error': 'Veuillez sélectionner les deux équipes.'}, status=400)

    if team_a_id == team_b_id:
        return JsonResponse({'error': 'Les équipes doivent être différentes.'}, status=400)

    try:
        team_a = Team.objects.get(pk=int(team_a_id))
        team_b = Team.objects.get(pk=int(team_b_id))
    except (ValueError, Team.DoesNotExist):
        return JsonResponse({'error': 'Équipe introuvable.'}, status=400)

    if date_str:
        try:
            match_date = datetime.fromisoformat(date_str)
            if match_date.tzinfo is None:
                match_date = timezone.make_aware(match_date, timezone.get_current_timezone())
        except ValueError:
            return JsonResponse({'error': 'Format de date invalide (ISO 8601 attendu).'}, status=400)
    else:
        now = timezone.localtime()
        match_date = (now + timedelta(days=1)).replace(hour=16, minute=0, second=0, microsecond=0)

    stadium, _ = Stadium.objects.get_or_create(
        name=stadium_name,
        defaults={'city': 'Douala', 'capacity': 5000},
    )

    match = Match.objects.create(
        date=match_date,
        team_a=team_a,
        team_b=team_b,
        stadium=stadium,
        status='upcoming',
    )

    result = {
        'id': match.pk,
        'team_a': {'name': team_a.name},
        'team_b': {'name': team_b.name},
        'date': match.date.strftime('%H:%M'),
        'stadium': stadium.name,
        'status': match.status,
        'score_a': match.score_a,
        'score_b': match.score_b,
    }

    return JsonResponse({'success': True, 'match': result})


@login_required(login_url='admin_login')
def api_dashboard_delete_matches(request):
    """Supprime tous les matchs en cours / programmés (admin)."""
    if not request.user.is_staff:
        return JsonResponse({'error': 'Forbidden'}, status=403)

    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    matches_to_delete = Match.objects.filter(status__in=['upcoming', 'live', 'paused'])
    deleted_ids = list(matches_to_delete.values_list('pk', flat=True))
    MatchLiveState.objects.filter(match__in=matches_to_delete).delete()
    matches_to_delete.delete()

    return JsonResponse({'success': True, 'deleted_match_ids': deleted_ids})


def api_dashboard_data_public(request):
    """API publique pour récupérer les données du tableau de bord utilisateur"""
    # Statistiques générales (publiques)
    total_teams = Team.objects.count()
    total_players = Player.objects.count()
    total_matches = Match.objects.count()
    finished_matches = Match.objects.filter(status='finished').count()
    live_matches = Match.objects.filter(status='live').count()
    completed_matches = finished_matches
    
    # Progression du tournoi
    tournament_progress = int((completed_matches / total_matches * 100)) if total_matches > 0 else 0
    
    # Matchs d'aujourd'hui
    today = timezone.now().date()
    todays_matches = []
    for match in Match.objects.filter(date__date=today).order_by('date'):
        match_data = {
            'id': match.pk,
            'team_a': {
                'name': match.team_a.name,
                'logo': match.team_a.logo.url if match.team_a.logo else None,
            },
            'team_b': {
                'name': match.team_b.name,
                'logo': match.team_b.logo.url if match.team_b.logo else None,
            },
            'date': match.date.strftime('%H:%M'),
            'stadium': match.stadium.name if match.stadium else 'À définir',
            'status': match.status,
            'score_a': match.score_a,
            'score_b': match.score_b,
            'period': None,  # Simplifié pour cette version
            'url': f'/dashboard/match/{match.pk}/',
        }
        todays_matches.append(match_data)
    
    data = {
        'stats': {
            'total_teams': total_teams,
            'total_players': total_players,
            'total_matches': total_matches,
            'finished_matches': finished_matches,
            'live_matches': live_matches,
            'tournament_progress': tournament_progress,
        },
        'todays_matches': todays_matches,
    }
    
    return JsonResponse(data)


@login_required(login_url='admin_login')
def admin_team_management(request):
    """Espace d'administration pour gérer les équipes et les joueurs."""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')

    teams = Team.objects.prefetch_related('players').order_by('group', 'name')
    context = {
        'teams': teams,
        'total_teams': teams.count(),
        'total_players': Player.objects.count(),
    }
    return render(request, 'admin_team_management.html', context)


@login_required(login_url='admin_login')
def admin_register_team(request):
    """Création d'équipe réservée à l'administration."""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')

    info = CompetitionInfo.objects.first()
    max_teams = info.teams_count if info else 20
    current_teams = Team.objects.count()

    if request.method == 'POST':
        if current_teams >= max_teams:
            messages.error(
                request,
                f'Le tournoi est complet avec {max_teams} équipes. Aucune nouvelle inscription n est possible.'
            )
            return redirect('admin_team_management')

        form = TeamRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            team = form.save()
            messages.success(request, f'L équipe "{team.name}" a été enregistrée dans la poule {team.group}.')
            return redirect('admin_team_management')
    else:
        form = TeamRegistrationForm()

    context = {
        'form': form,
        'max_teams': max_teams,
        'current_teams': current_teams,
        'teams_left': max_teams - current_teams,
        'is_full': current_teams >= max_teams,
    }
    return render(request, 'register_team.html', context)


@login_required(login_url='admin_login')
def admin_team_players_management(request, pk):
    """Gestion admin des joueurs d'une équipe."""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')

    team = get_object_or_404(Team, pk=pk)
    players = team.players.all()
    players_count = players.count()
    can_add_more = players_count < 15

    context = {
        'team': team,
        'players': players,
        'players_count': players_count,
        'can_add_more': can_add_more,
        'max_players': 15,
    }
    return render(request, 'team_players_management.html', context)


@login_required(login_url='admin_login')
def admin_add_player_to_team(request, team_pk):
    """Ajout d'un joueur par l'administration."""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')

    team = get_object_or_404(Team, pk=team_pk)

    if team.players.count() >= 15:
        messages.error(request, 'Votre équipe a atteint le nombre maximum de 15 joueurs.')
        return redirect('team_players_management', pk=team_pk)

    if request.method == 'POST':
        form = PlayerRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            player = form.save(commit=False)
            player.team = team
            player.save()
            messages.success(request, f'Le joueur "{player.full_name}" a été ajouté à l équipe.')
            return redirect('team_players_management', pk=team_pk)
    else:
        form = PlayerRegistrationForm()

    context = {
        'form': form,
        'team': team,
    }
    return render(request, 'add_player.html', context)


@login_required(login_url='admin_login')
def admin_delete_player(request, team_pk, player_pk):
    """Suppression admin d'un joueur."""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')

    team = get_object_or_404(Team, pk=team_pk)
    player = get_object_or_404(Player, pk=player_pk, team=team)

    if request.method == 'POST':
        player_name = player.full_name
        player.delete()
        messages.success(request, f'Le joueur "{player_name}" a été supprimé de l équipe.')
        return redirect('team_players_management', pk=team_pk)

    context = {
        'team': team,
        'player': player,
    }
    return render(request, 'confirm_delete_player.html', context)


def team_players_management(request, pk):
    """Gestion des joueurs d'une équipe"""
    team = get_object_or_404(Team, pk=pk)
    
    # Vérifier si l'utilisateur accède via l'email de contact ou s'il est admin
    email_token = request.GET.get('email')
    if email_token != team.contact_email and not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé. Email incorrect.')
    
    players = team.players.all()
    players_count = players.count()
    can_add_more = players_count < 15
    
    context = {
        'team': team,
        'players': players,
        'players_count': players_count,
        'can_add_more': can_add_more,
        'max_players': 15,
        'email_token': email_token,
    }
    return render(request, 'team_players_management.html', context)


def add_player_to_team(request, team_pk):
    """Ajouter un joueur à une équipe"""
    team = get_object_or_404(Team, pk=team_pk)
    email_token = request.GET.get('email')
    
    # Vérifier l'accès
    if email_token != team.contact_email and not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé. Email incorrect.')
    
    # Vérifier la limite
    if team.players.count() >= 15:
        messages.error(request, 'Votre équipe a atteint le nombre maximum de 15 joueurs.')
        return redirect('team_players_management', pk=team_pk)
    
    if request.method == 'POST':
        form = PlayerRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            player = form.save(commit=False)
            player.team = team
            player.save()
            messages.success(request, f'Le joueur "{player.full_name}" a été ajouté à votre équipe.')
            return redirect('team_players_management', pk=team_pk)
    else:
        form = PlayerRegistrationForm()
    
    context = {
        'form': form,
        'team': team,
        'email_token': email_token,
    }
    return render(request, 'add_player.html', context)


def delete_player(request, team_pk, player_pk):
    """Supprimer un joueur d'une équipe"""
    team = get_object_or_404(Team, pk=team_pk)
    player = get_object_or_404(Player, pk=player_pk, team=team)
    email_token = request.GET.get('email')
    
    # Vérifier l'accès
    if email_token != team.contact_email and not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé. Email incorrect.')
    
    if request.method == 'POST':
        player_name = player.full_name
        player.delete()
        messages.success(request, f'Le joueur "{player_name}" a été supprimé de votre équipe.')
        return redirect('team_players_management', pk=team_pk)
    
    context = {
        'team': team,
        'player': player,
        'email_token': email_token,
    }
    return render(request, 'confirm_delete_player.html', context)


# ==================== TABLEAU DE BORD EN TEMPS RÉEL ====================

from django.urls import reverse


def dashboard_home(request):
    """Page d'accueil du tableau de bord avec options de connexion"""
    now = timezone.now()

    # Match le plus proche à venir ou en cours (aujourd'hui ou plus tard)
    next_match = Match.objects.filter(date__gte=now).order_by('date').first()

    # Si aucun match programmé, on renvoie vers la page d'accueil publique
    user_access_url = reverse('home')
    if next_match:
        user_access_url = reverse('user_dashboard')

    context = {
        'user_access_url': user_access_url,
    }
    return render(request, 'dashboard_home.html', context)


def user_dashboard(request):
    """Tableau de bord utilisateur avec match en direct"""
    now = timezone.now()

    # Trouver le match en cours ou le prochain
    current_match = Match.objects.filter(
        Q(status='live') | Q(date__lte=now, date__gte=now - timedelta(hours=3))
    ).order_by('-date').first()

    if not current_match:
        # Match le plus proche à venir
        current_match = Match.objects.filter(date__gte=now).order_by('date').first()

    if not current_match:
        # Aucun match, rediriger vers home
        return redirect('home')

    # Utiliser la même logique que match_live_view
    live_state, _ = MatchLiveState.objects.get_or_create(match=current_match)

    # Synchroniser les scores
    if (current_match.score_a or 0) != (live_state.current_score_a or 0) or (current_match.score_b or 0) != (live_state.current_score_b or 0):
        live_state.current_score_a = current_match.score_a or 0
        live_state.current_score_b = current_match.score_b or 0
        live_state.save()

    events = current_match.events.all()
    
    context = {
        'match': current_match,
        'live_state': live_state,
        'events': events,
    }
    return render(request, 'user_dashboard.html', context)


def admin_login(request):
    """Connexion administrateur"""
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        admin_code = request.POST.get('admin_code')

        user = authenticate(request, username=username, password=password)
        
        if user is None:
            error_message = 'Identifiants incorrects.'
        elif not user.is_staff:
            error_message = 'Vous n\'avez pas les droits administrateur.'
        elif admin_code != '300505':
            error_message = 'Code confidentiel incorrect. Accès refusé.'
            user = None
        else:
            login(request, user)
            next_url = request.POST.get('next') or request.GET.get('next')
            if is_ajax:
                return JsonResponse({'success': True, 'next': next_url})

            display_name = user.get_full_name().strip() or user.first_name.strip() or user.username
            messages.success(request, f'Bienvenue {display_name}. Connexion administrateur réussie.')
            if next_url:
                return redirect(next_url)
            return redirect('admin_dashboard')

        if is_ajax:
            return JsonResponse({'success': False, 'error': error_message}, status=400)

        messages.error(request, error_message)
        return redirect('admin_login')

    if is_ajax:
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    return render(request, 'admin_login.html')


def admin_logout(request):
    """Déconnexion de l'administrateur."""
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    logout(request)
    if is_ajax:
        return JsonResponse({'success': True})

    messages.success(request, 'Déconnexion réussie.')
    return redirect('dashboard_home')


def is_admin(user):
    """Vérifier si l'utilisateur est admin"""
    return user.is_authenticated and user.is_staff



@login_required(login_url='admin_login')
def admin_schedule_match(request):
    """Formulaire d'organisation d'un nouveau match"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')

    teams_by_group = {
        'A': Team.objects.filter(group='A'),
        'B': Team.objects.filter(group='B'),
        'C': Team.objects.filter(group='C'),
        'D': Team.objects.filter(group='D'),
    }
    stadiums = Stadium.objects.all()

    if request.method == 'POST':
        form = MatchScheduleForm(request.POST)
        if form.is_valid():
            match = form.save(commit=False)
            match.status = 'upcoming'
            match.save()
            return redirect('match_scheduled_confirmation', match_pk=match.pk)
    else:
        form = MatchScheduleForm()

    context = {
        'form': form,
        'teams_by_group': teams_by_group,
        'stadiums': stadiums,
    }
    return render(request, 'admin_schedule_match.html', context)


@login_required(login_url='admin_login')
def match_scheduled_confirmation(request, match_pk):
    """Page de confirmation après programmation d'un match"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    match = get_object_or_404(Match, pk=match_pk)
    
    context = {
        'match': match,
    }
    return render(request, 'match_scheduled_confirmation.html', context)


@login_required(login_url='admin_login')
def admin_match_control(request, match_pk):
    """Interface de contrôle du match (admin)"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    match = get_object_or_404(Match, pk=match_pk)
    live_state, _ = MatchLiveState.objects.get_or_create(match=match)

    # Synchroniser les scores entre le match et l'état live
    if (match.score_a or 0) != (live_state.current_score_a or 0) or (match.score_b or 0) != (live_state.current_score_b or 0):
        live_state.current_score_a = match.score_a or 0
        live_state.current_score_b = match.score_b or 0
        live_state.save()

    def serialize_match():
        """Retourne l'état du match / live pour les requêtes AJAX."""
        elapsed_time = get_match_elapsed_seconds(match, live_state)

        events_data = []
        for event in match.events.all().order_by('id'):
            events_data.append({
                'id': event.pk,
                'type': event.type,
                'type_display': event.get_type_display(),
                'minute': event.minute,
                'team': event.player.team.name if event.player and event.player.team else None,
                'player_name': event.player.full_name if event.player else None,
            })

        return {
            'match': {
                'id': match.pk,
                'status': match.status,
                'score_a': match.score_a,
                'score_b': match.score_b,
                'team_a': match.team_a.name,
                'team_b': match.team_b.name,
            },
            'live_state': {
                'is_running': live_state.is_running,
                'elapsed_time': elapsed_time,
                'current_period': live_state.current_period,
            },
            'events': events_data,
        }

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    if request.method == 'GET' and is_ajax:
        return JsonResponse(serialize_match())

    # Traiter les actions
    if request.method == 'POST':
        action = request.POST.get('action')
        now = timezone.now()

        if action == 'start_match':
            match.status = 'live'
            match.score_a = 0
            match.score_b = 0
            live_state.is_running = True
            live_state.current_score_a = 0
            live_state.current_score_b = 0
            live_state.started_at = now
            live_state.paused_at = None
            live_state.elapsed_time = live_state.elapsed_time or 0
            match.save()
            live_state.save()
            messages.success(request, 'Le match a commencé.')
        
        elif action == 'pause_match':
            match.status = 'paused'
            if live_state.is_running and live_state.started_at:
                live_state.elapsed_time += int((now - live_state.started_at).total_seconds())
            live_state.is_running = False
            live_state.paused_at = now
            live_state.started_at = None
            match.save()
            live_state.save()
            messages.success(request, 'Match en pause.')
        
        elif action == 'resume_match':
            # Verifier que le match n'est pas termine
            if match.status == 'finished':
                messages.error(request, 'Ce match est terminé et ne peut plus être relancé.')
                return redirect('admin_match_control', match_pk=match_pk)
            
            match.status = 'live'
            live_state.is_running = True
            live_state.started_at = now
            live_state.paused_at = None
            match.save()
            live_state.save()
            messages.success(request, 'Match repris.')
        
        elif action == 'end_match':
            match.status = 'finished'
            match.score_a = live_state.current_score_a or 0 if match.score_a is None else match.score_a
            match.score_b = live_state.current_score_b or 0 if match.score_b is None else match.score_b
            if live_state.is_running and live_state.started_at:
                live_state.elapsed_time += int((now - live_state.started_at).total_seconds())
            live_state.is_running = False
            live_state.started_at = None
            live_state.paused_at = now
            match.save()
            live_state.save()
            
            # Enregistrer les stats et mettre a jour le classement
            update_standings_after_match(match)
            
            messages.success(request, 'Le match a été terminé et les stats ont été enregistrées.')
        
        elif action in ['goal_team_a', 'goal_team_b', 'yellow_team_a', 'yellow_team_b', 'red_team_a', 'red_team_b', 'substitution_team_a', 'substitution_team_b']:
            # Actions par defaut si boutons classiques sont utilises
            if match.status == 'finished':
                messages.error(request, "Ce match est terminé, l'action ne peut pas être enregistrée.")
                return redirect('admin_match_control', match_pk=match_pk)

            default_player_id = request.POST.get('player')
            default_minute = request.POST.get('event_minute') or request.POST.get('manual_time') or live_state.elapsed_time
            event_type = 'goal' if 'goal' in action else ('yellow_card' if 'yellow' in action else ('red_card' if 'red' in action else ('substitution' if 'substitution' in action else 'custom')))
            team = 'A' if action.endswith('_team_a') or action.endswith('_team_a') else 'B'

            player = None
            if default_player_id:
                try:
                    player = Player.objects.get(pk=int(default_player_id))
                except Player.DoesNotExist:
                    player = None

            try:
                minute = int(default_minute)
            except (TypeError, ValueError):
                minute = 0

            # Mise a jour du score uniquement pour les buts
            if event_type == 'goal':
                if team == 'A':
                    match.score_a = (match.score_a or 0) + 1
                    live_state.current_score_a = (live_state.current_score_a or 0) + 1
                else:
                    match.score_b = (match.score_b or 0) + 1
                    live_state.current_score_b = (live_state.current_score_b or 0) + 1
                match.save()
                live_state.save()

            Event.objects.create(
                match=match,
                type=event_type,
                minute=minute,
                player=player,
                description=f"{event_type.replace('_', ' ').title()} {'par ' + player.full_name if player else ''}"
            )
            live_state.elapsed_time = minute * 60
            live_state.save(update_fields=['elapsed_time'])

            label_team = match.team_a.name if team == 'A' else match.team_b.name
            messages.success(request, f"{event_type.replace('_', ' ').title()} enregistrée pour {label_team} (minute {minute}).")

        elif action == 'add_match_event':
            # Ajout depuis modal des event type goal/yellow/red/substitution avec buteur/passeur
            if match.status == 'finished':
                error_msg = "Ce match est termine, impossible d'ajouter un evenement."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_match_control', match_pk=match_pk)

            event_type = request.POST.get('event_type')
            team = request.POST.get('team')
            minute_raw = request.POST.get('event_minute')
            player_id = request.POST.get('scorer')
            passer_id = request.POST.get('passer')

            if not event_type or not team or not minute_raw or not player_id:
                error_msg = "Remplissez tous les champs obligatoires pour l'evenement."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_match_control', match_pk=match_pk)

            try:
                minute = int(minute_raw)
                if minute < 0 or minute > 120:
                    raise ValueError
            except ValueError:
                error_msg = 'La minute doit être comprise entre 0 et 120.'
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_match_control', match_pk=match_pk)

            player = get_object_or_404(Player, pk=player_id)
            passer = None
            if passer_id:
                try:
                    passer = Player.objects.get(pk=passer_id)
                except Player.DoesNotExist:
                    passer = None

            if team == 'A' and player.team != match.team_a:
                error_msg = "Le joueur sélectionné doit appartenir à l'équipe A."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_match_control', match_pk=match_pk)
            if team == 'B' and player.team != match.team_b:
                error_msg = "Le joueur sélectionné doit appartenir à l'équipe B."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_match_control', match_pk=match_pk)

            # Mise a jour du score sur but
            if event_type == 'goal':
                if team == 'A':
                    match.score_a = (match.score_a or 0) + 1
                    live_state.current_score_a = (live_state.current_score_a or 0) + 1
                else:
                    match.score_b = (match.score_b or 0) + 1
                    live_state.current_score_b = (live_state.current_score_b or 0) + 1
                match.save()
                live_state.save()

            desc = ''
            if event_type == 'goal':
                desc = f"But de {player.full_name}"
                if passer:
                    desc += f" (passeur: {passer.full_name})"
            elif event_type == 'yellow_card':
                desc = f"Carton jaune pour {player.full_name}"
            elif event_type == 'red_card':
                desc = f"Carton rouge pour {player.full_name}"
            elif event_type == 'substitution':
                desc = f"Remplacement pour {player.full_name}"
            else:
                desc = request.POST.get('event_description', '')

            Event.objects.create(
                match=match,
                type=event_type,
                minute=minute,
                player=player,
                description=desc,
                assistant=passer if passer else None,
            )
            live_state.elapsed_time = minute * 60
            live_state.save(update_fields=['elapsed_time'])

            success_msg = f'Evenement "{desc}" (minute {minute}) enregistre.'
            if is_ajax:
                return JsonResponse({'success': True, 'message': success_msg})
            messages.success(request, success_msg)

        elif action == 'add_custom_event':
            # Ajouter un evenement personnalise
            minute = request.POST.get('event_minute')
            description = request.POST.get('event_description')
            
            if not minute or not description:
                error_msg = "Veuillez saisir la minute et la description de l'evenement."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_match_control', match_pk=match_pk)
            
            try:
                minute = int(minute)
                if minute < 0 or minute > 120:
                    raise ValueError
            except ValueError:
                error_msg = 'La minute doit être un nombre entre 0 et 120.'
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_match_control', match_pk=match_pk)
            
            Event.objects.create(
                match=match,
                type='custom',
                minute=minute,
                description=description.strip(),
            )
            live_state.elapsed_time = minute * 60
            live_state.save(update_fields=['elapsed_time'])
            success_msg = f'Événement ajouté : "{description}" à la {minute}e minute.'
            if is_ajax:
                return JsonResponse({'success': True, 'message': success_msg})
            messages.success(request, success_msg)

        elif action == 'delete_match':
            # Supprimer le match et son état live
            MatchLiveState.objects.filter(match=match).delete()
            match.delete()
            messages.success(request, 'Match supprimé.')

            if is_ajax:
                return JsonResponse({'success': True, 'deleted_match_id': match_pk})
            return redirect('admin_dashboard')

        if is_ajax:
            return JsonResponse(serialize_match())

        return redirect('admin_match_control', match_pk=match_pk)
    
    events = match.events.all()
    
    context = {
        'match': match,
        'live_state': live_state,
        'current_elapsed_minute': get_match_elapsed_minute(match, live_state),
        'events': events,
        'team_a_players': match.team_a.players.all(),
        'team_b_players': match.team_b.players.all(),
        'minutes': list(range(0, 121)),
    }
    return render(request, 'admin_match_control.html', context)


@login_required(login_url='admin_login')
def admin_match_edit_info(request, match_pk):
    """Interface pour modifier les informations d'un match"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    match = get_object_or_404(Match, pk=match_pk)
    
    if request.method == 'POST':
        from .forms import MatchInfoForm
        form = MatchInfoForm(request.POST, instance=match)
        if form.is_valid():
            form.save()
            messages.success(request, 'Les informations du match ont été mises à jour.')
            return redirect('admin_match_control', match_pk=match_pk)
    else:
        from .forms import MatchInfoForm
        form = MatchInfoForm(instance=match)
    
    context = {
        'match': match,
        'form': form,
    }
    return render(request, 'admin_match_edit_info.html', context)


@login_required(login_url='admin_login')
def admin_publications_list(request):
    """Liste des publications pour l'admin"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    publications = Publication.objects.all()
    
    context = {
        'publications': publications,
    }
    return render(request, 'admin_publications_list.html', context)


@login_required(login_url='admin_login')
def admin_publication_create(request):
    """Créer une nouvelle publication"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    if request.method == 'POST':
        from .forms import PublicationForm
        form = PublicationForm(request.POST, request.FILES)
        if form.is_valid():
            publication = form.save()
            messages.success(request, f'Publication "{publication.title}" créée avec succès.')
            return redirect('admin_publications_list')
    else:
        from .forms import PublicationForm
        form = PublicationForm()
    
    context = {
        'form': form,
        'action': 'Créer',
    }
    return render(request, 'admin_publication_form.html', context)


@login_required(login_url='admin_login')
def admin_publication_edit(request, publication_pk):
    """Modifier une publication"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    publication = get_object_or_404(Publication, pk=publication_pk)
    
    if request.method == 'POST':
        from .forms import PublicationForm
        form = PublicationForm(request.POST, request.FILES, instance=publication)
        if form.is_valid():
            publication = form.save()
            messages.success(request, f'Publication "{publication.title}" mise à jour.')
            return redirect('admin_publications_list')
    else:
        from .forms import PublicationForm
        form = PublicationForm(instance=publication)
    
    context = {
        'form': form,
        'action': 'Modifier',
        'publication': publication,
    }
    return render(request, 'admin_publication_form.html', context)


@login_required(login_url='admin_login')
def admin_publication_delete(request, publication_pk):
    """Supprimer une publication"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    publication = get_object_or_404(Publication, pk=publication_pk)
    
    if request.method == 'POST':
        title = publication.title
        publication.delete()
        messages.success(request, f'Publication "{title}" supprimée.')
        return redirect('admin_publications_list')
    
    context = {
        'publication': publication,
    }
    return render(request, 'admin_publication_confirm_delete.html', context)


def actu_page(request):
    """Page Actu : Statistiques + Publications + Scores des matchs"""
    # Récupérer les stats globales
    total_teams = Team.objects.count()
    total_players = Player.objects.count()
    total_matches = Match.objects.count()
    finished_matches = Match.objects.filter(status='finished').count()
    
    # Récupérer les publications publiées
    publications = Publication.objects.filter(is_published=True).order_by('-published_at')[:10]
    
    # Récupérer les matchs terminés avec scores
    finished_matches_with_scores = list(
        Match.objects.filter(status='finished')
        .select_related('team_a', 'team_b')
        .order_by('-date')[:6]
    )
    for match in finished_matches_with_scores:
        match.detail_url = reverse('match_live_view', args=[match.pk])

    # Meilleur buteur et meilleur passeur (global)
    best_scorer = Player.objects.order_by('-goals').first()
    best_assist = Player.objects.order_by('-assists').first()
    from django.db.models import F
    best_player = Player.objects.annotate(performance_score=F('goals') + F('assists')).order_by('-performance_score').first()

    top_scorers = list(Player.objects.order_by('-goals')[:5])
    top_assists = list(Player.objects.order_by('-assists')[:5])

    context = {
        'total_teams': total_teams,
        'total_players': total_players,
        'total_matches': total_matches,
        'finished_matches': finished_matches,
        'publications': publications,
        'finished_matches_with_scores': finished_matches_with_scores,
        'best_scorer': best_scorer,
        'best_assist': best_assist,
        'best_player': best_player,
        'top_scorers': top_scorers,
        'top_assists': top_assists,
    }
    return render(request, 'actu.html', context)


def match_live_view(request, match_pk):
    """Vue en direct pour les utilisateurs (suivi en temps réel)"""
    match = get_object_or_404(Match, pk=match_pk)
    live_state, _ = MatchLiveState.objects.get_or_create(match=match)

    # Synchroniser les scores entre le match et l'état live
    if (match.score_a or 0) != (live_state.current_score_a or 0) or (match.score_b or 0) != (live_state.current_score_b or 0):
        live_state.current_score_a = match.score_a or 0
        live_state.current_score_b = match.score_b or 0
        live_state.save()

    events = match.events.all()
    
    context = {
        'match': match,
        'live_state': live_state,
        'events': events,
        'elapsed_time_seconds': get_match_elapsed_seconds(match, live_state),
        'elapsed_time_minutes': get_match_elapsed_minute(match, live_state),
        'team_a_players': match.team_a.players.all(),
        'team_b_players': match.team_b.players.all(),
    }
    return render(request, 'match_live_view.html', context)


def api_match_live_state_public(request, match_pk):
    """API endpoint public pour récupérer l'état du match en JSON (pour les utilisateurs)"""
    match = get_object_or_404(Match, pk=match_pk)
    live_state, _ = MatchLiveState.objects.get_or_create(match=match)

    # Mettre à jour le temps écoulé si le match est en cours
    elapsed_time = get_match_elapsed_seconds(match, live_state)

    # Récupérer les événements
    events = []
    for event in match.events.all().order_by('id'):
        event_data = {
            'id': event.pk,
            'type': event.type,
            'type_display': event.get_type_display(),
            'minute': event.minute,
            'timestamp': event.created_at.isoformat() if event.created_at else None,
            'team': event.player.team.name if event.player and event.player.team else None,
            'player': {
                'id': event.player.pk,
                'name': event.player.full_name,
                'team': event.player.team.name if event.player and event.player.team else None,
            } if event.player else None,
        }
        events.append(event_data)
    
    data = {
        'match_id': match.pk,
        'team_a': {
            'name': match.team_a.name,
            'score': live_state.current_score_a if live_state else match.score_a,
        },
        'team_b': {
            'name': match.team_b.name,
            'score': live_state.current_score_b if live_state else match.score_b,
        },
        'elapsed_time': elapsed_time,
        'timer_started_at': live_state.started_at.isoformat() if live_state.started_at else None,
        'timer_offset': elapsed_time,
        'period': live_state.current_period if live_state else 1,
        'is_running': live_state.is_running if live_state else (match.status == 'live'),
        'status': match.status,
        'events': events,
    }
    
    return JsonResponse(data)


@login_required(login_url='admin_login')
def api_match_live_state(request, match_pk):
    """API endpoint pour récupérer l'état du match en JSON (auto-refresh)"""
    if not request.user.is_staff:
        return JsonResponse({'error': 'Forbidden'}, status=403)
    
    match = get_object_or_404(Match, pk=match_pk)
    live_state, _ = MatchLiveState.objects.get_or_create(match=match)

    elapsed_time = get_match_elapsed_seconds(match, live_state)

    # Récupérer les événements
    events = []
    for event in match.events.all().order_by('id'):
        event_data = {
            'id': event.pk,
            'type': event.type,
            'type_display': event.get_type_display(),
            'minute': event.minute,
            'timestamp': event.created_at.isoformat() if event.created_at else None,
            'team': event.player.team.name if event.player and event.player.team else None,
            'player': {
                'id': event.player.pk,
                'name': event.player.full_name,
                'team': event.player.team.name if event.player and event.player.team else None,
            } if event.player else None,
        }
        events.append(event_data)
    
    data = {
        'match_id': match.pk,
        'team_a': {
            'name': match.team_a.name,
            'score': live_state.current_score_a if live_state else match.score_a,
        },
        'team_b': {
            'name': match.team_b.name,
            'score': live_state.current_score_b if live_state else match.score_b,
        },
        'elapsed_time': elapsed_time,
        'timer_started_at': live_state.started_at.isoformat() if live_state.started_at else None,
        'timer_offset': elapsed_time,
        'period': live_state.current_period if live_state else 1,
        'is_running': live_state.is_running if live_state else (match.status == 'live'),
        'status': match.status,
        'events': events,
    }
    
    return JsonResponse(data)

from django.shortcuts import render, get_object_or_404
from core.models import Match

def admin_match_detail(request, pk):
    match = get_object_or_404(Match, pk=pk)
    live_state = getattr(match, 'live_state', None)
    minutes = list(range(0, 121))  # liste de 0 à 120 inclus

    return render(request, 'admin_match_detail.html', {
        'match': match,
        'live_state': live_state,
        'minutes': minutes
    })


# ==================== FINALS MANAGEMENT SYSTEM ====================

@login_required(login_url='admin_login')
def admin_finals_list(request):
    """Liste des équipes qualifiées pour les phases finales"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    finalists = FinalistTeam.objects.all()
    final_matches = sort_final_matches(FinalMatch.objects.all())
    
    context = {
        'finalists': finalists,
        'final_matches': final_matches,
        'final_matches_by_round': build_final_matches_by_round(final_matches),
        'finalists_count': finalists.count(),
        'finalists_max_count': FINALISTS_MAX_COUNT,
        'can_add_more': finalists.count() < FINALISTS_MAX_COUNT,
    }
    return render(request, 'admin_finals_list.html', context)


@login_required(login_url='admin_login')
def admin_finalist_register(request):
    """Enregistrer une nouvelle équipe pour les phases finales"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    # Récupérer les équipes déjà enregistrées
    registered_team_ids = FinalistTeam.objects.values_list('original_team_id', flat=True)
    available_teams = Team.objects.exclude(pk__in=registered_team_ids).order_by('name')
    
    if request.method == 'POST':
        team_id = request.POST.get('team_id')
        
        if not team_id:
            messages.error(request, 'Veuillez sélectionner une équipe.')
            return redirect('admin_finalist_register')
        
        try:
            team = Team.objects.get(pk=int(team_id))
        except (ValueError, Team.DoesNotExist):
            messages.error(request, 'Équipe introuvable.')
            return redirect('admin_finalist_register')
        
        # Vérifier la limite de 4 équipes
        if FinalistTeam.objects.count() >= FINALISTS_MAX_COUNT:
            messages.error(request, f'Le maximum de {FINALISTS_MAX_COUNT} équipes finales a été atteint.')
            return redirect('admin_finalist_register')
        
        # Vérifier si l'équipe est déjà enregistrée
        if FinalistTeam.objects.filter(original_team=team).exists():
            messages.error(request, f'L\'équipe "{team.name}" est déjà enregistrée pour les phases finales.')
            return redirect('admin_finalist_register')
        
        # Créer FinalistTeam avec les stats des équipes
        finalist = FinalistTeam.objects.create(
            original_team=team,
            name=team.name,
            city=team.city,
            logo=team.logo,
            coach_name=team.coach_name,
            contact_email=team.contact_email,
            group=team.group,
            played=team.played,
            wins=team.wins,
            draws=team.draws,
            losses=team.losses,
            goals_for=team.goals_for,
            goals_against=team.goals_against,
            points=team.points,
        )
        
        messages.success(request, f'L\'équipe "{team.name}" a été enregistrée pour les phases finales.')
        return redirect('admin_finals_list')
    
    context = {
        'available_teams': available_teams,
        'finalists_count': FinalistTeam.objects.count(),
        'finalists_max_count': FINALISTS_MAX_COUNT,
    }
    return render(request, 'admin_finalist_register.html', context)


@login_required(login_url='admin_login')
def admin_final_match_schedule(request):
    """Programmer un match des phases finales"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    finalists = FinalistTeam.objects.all().order_by('name')
    stadiums = Stadium.objects.all()
    
    if request.method == 'POST':
        team_a_id = request.POST.get('team_a')
        team_b_id = request.POST.get('team_b')
        round_name = request.POST.get('round', 'quarter_final')
        date_str = request.POST.get('date')
        time_str = request.POST.get('time', '16:00')
        stadium_id = request.POST.get('stadium')
        
        # Validation
        if not team_a_id or not team_b_id:
            messages.error(request, 'Veuillez sélectionner les deux équipes.')
            return redirect('admin_final_match_schedule')
        
        if team_a_id == team_b_id:
            messages.error(request, 'Les équipes doivent être différentes.')
            return redirect('admin_final_match_schedule')

        valid_rounds = {choice[0] for choice in FinalMatch.ROUND_CHOICES}
        if round_name not in valid_rounds:
            messages.error(request, 'Le type de match sélectionné est invalide.')
            return redirect('admin_final_match_schedule')
        
        try:
            team_a = FinalistTeam.objects.get(pk=int(team_a_id))
            team_b = FinalistTeam.objects.get(pk=int(team_b_id))
        except (ValueError, FinalistTeam.DoesNotExist):
            messages.error(request, 'Une ou deux équipes sont introuvables.')
            return redirect('admin_final_match_schedule')
        
        # Récupérer le stade
        stadium = None
        if stadium_id:
            try:
                stadium = Stadium.objects.get(pk=int(stadium_id))
            except (ValueError, Stadium.DoesNotExist):
                pass
        
        if not stadium:
            stadium, _ = Stadium.objects.get_or_create(
                name='Stade Principal',
                defaults={'city': 'Douala', 'capacity': 5000}
            )
        
        # Créer la date-heure
        if date_str and time_str:
            try:
                match_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
                match_dt = timezone.make_aware(match_dt, timezone.get_current_timezone())
            except ValueError:
                messages.error(request, 'Format de date/heure invalide.')
                return redirect('admin_final_match_schedule')
        else:
            match_dt = timezone.now() + timedelta(days=1)
        
        # Créer le match
        final_match = FinalMatch.objects.create(
            team_a=team_a,
            team_b=team_b,
            date=match_dt,
            stadium=stadium,
            round=round_name,
            status='upcoming',
        )
        
        messages.success(request, f'Match programmé : {team_a.name} vs {team_b.name}')
        return redirect('admin_finals_list')
    
    context = {
        'finalists': finalists,
        'stadiums': stadiums,
        'round_choices': FinalMatch.ROUND_CHOICES,
    }
    return render(request, 'admin_final_match_schedule.html', context)


@login_required(login_url='admin_login')
def admin_final_match_control(request, final_match_pk):
    """Interface de contrôle des matchs de phases finales"""
    if not request.user.is_staff:
        return HttpResponseForbidden('Accès refusé.')
    
    final_match = get_object_or_404(FinalMatch, pk=final_match_pk)
    live_state, created = FinalMatchLiveState.objects.get_or_create(match=final_match)

    # Synchroniser les scores
    if (final_match.score_a or 0) != (live_state.current_score_a or 0) or (final_match.score_b or 0) != (live_state.current_score_b or 0):
        live_state.current_score_a = final_match.score_a or 0
        live_state.current_score_b = final_match.score_b or 0
        live_state.save()
    
    def serialize_match():
        """Retourne l'état du match pour les requêtes AJAX"""
        elapsed_time = get_final_match_elapsed_seconds(final_match, live_state)
        
        return {
            'match': {
                'id': final_match.pk,
                'status': final_match.status,
                'score_a': final_match.score_a,
                'score_b': final_match.score_b,
                'team_a': final_match.team_a.name,
                'team_b': final_match.team_b.name,
            },
            'live_state': {
                'is_running': live_state.is_running,
                'elapsed_time': elapsed_time,
                'current_period': live_state.current_period,
            },
        }
    
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    if request.method == 'GET' and is_ajax:
        return JsonResponse(serialize_match())
    
    # Traiter les actions
    if request.method == 'POST':
        action = request.POST.get('action')
        now = timezone.now()
        
        if action == 'start_match':
            final_match.status = 'live'
            final_match.score_a = 0
            final_match.score_b = 0
            live_state.is_running = True
            live_state.current_score_a = 0
            live_state.current_score_b = 0
            live_state.started_at = now
            live_state.paused_at = None
            live_state.elapsed_time = live_state.elapsed_time or 0
            final_match.save()
            live_state.save()
            messages.success(request, 'Le match a commence.')
        
        elif action == 'pause_match':
            final_match.status = 'paused'
            if live_state.is_running and live_state.started_at:
                live_state.elapsed_time += int((now - live_state.started_at).total_seconds())
            live_state.is_running = False
            live_state.paused_at = now
            live_state.started_at = None
            final_match.save()
            live_state.save()
            messages.success(request, 'Match en pause.')
        
        elif action == 'resume_match':
            if final_match.status == 'finished':
                messages.error(request, 'Ce match est terminé et ne peut plus être relancé.')
                return redirect('admin_final_match_control', final_match_pk=final_match_pk)
            
            final_match.status = 'live'
            live_state.is_running = True
            live_state.started_at = now
            live_state.paused_at = None
            final_match.save()
            live_state.save()
            messages.success(request, 'Match repris.')
        
        elif action == 'end_match':
            final_match.status = 'finished'
            final_match.score_a = live_state.current_score_a or 0 if final_match.score_a is None else final_match.score_a
            final_match.score_b = live_state.current_score_b or 0 if final_match.score_b is None else final_match.score_b
            if live_state.is_running and live_state.started_at:
                live_state.elapsed_time += int((now - live_state.started_at).total_seconds())
            live_state.is_running = False
            live_state.started_at = None
            live_state.paused_at = now
            final_match.save()
            live_state.save()
            messages.success(request, 'Le match a ete termine.')
        
        elif action == 'delete_match':
            final_match.delete()
            messages.success(request, 'Match supprimé.')
            
            if is_ajax:
                return JsonResponse({'success': True, 'deleted_match_id': final_match_pk})
            return redirect('admin_finals_list')
        
        elif action == 'update_score':
            team = request.POST.get('team')
            score = int(request.POST.get('score', 0))
            
            if team == 'a':
                final_match.score_a = score
                live_state.current_score_a = score
            elif team == 'b':
                final_match.score_b = score
                live_state.current_score_b = score
            
            final_match.save()
            live_state.save()
            messages.success(request, 'Score mis a jour.')
        
        elif action == 'add_match_event':
            # Ajout depuis modal des event type goal/yellow/red/substitution
            if final_match.status == 'finished':
                error_msg = "Ce match est termine, impossible d'ajouter un evenement."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_final_match_control', final_match_pk=final_match_pk)

            event_type = request.POST.get('event_type')
            team = request.POST.get('team')
            minute_raw = request.POST.get('event_minute')
            player_name = request.POST.get('scorer')
            assistant_name = request.POST.get('passer')

            if not event_type or not team or not minute_raw or not player_name:
                error_msg = "Remplissez tous les champs obligatoires pour l'evenement."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_final_match_control', final_match_pk=final_match_pk)

            try:
                minute = int(minute_raw)
                if minute < 0 or minute > 120:
                    raise ValueError
            except ValueError:
                error_msg = 'La minute doit être comprise entre 0 et 120.'
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_final_match_control', final_match_pk=final_match_pk)

            # Mise a jour du score sur but
            if event_type == 'goal':
                if team == 'A':
                    final_match.score_a = (final_match.score_a or 0) + 1
                    live_state.current_score_a = (live_state.current_score_a or 0) + 1
                else:
                    final_match.score_b = (final_match.score_b or 0) + 1
                    live_state.current_score_b = (live_state.current_score_b or 0) + 1
                final_match.save()
                live_state.save()

            desc = ''
            if event_type == 'goal':
                desc = f"But de {player_name}"
                if assistant_name:
                    desc += f" (passeur: {assistant_name})"
            elif event_type == 'yellow_card':
                desc = f"Carton jaune pour {player_name}"
            elif event_type == 'red_card':
                desc = f"Carton rouge pour {player_name}"
            elif event_type == 'substitution':
                desc = f"Remplacement - {player_name} entre, {assistant_name} sort"
            else:
                desc = request.POST.get('event_description', '')

            FinalMatchEvent.objects.create(
                final_match=final_match,
                type=event_type,
                minute=minute,
                team=team,
                player_name=player_name,
                assistant_name=assistant_name,
                description=desc,
            )
            live_state.elapsed_time = minute * 60
            live_state.save(update_fields=['elapsed_time'])

            success_msg = f'Evenement "{desc}" (minute {minute}) enregistre.'
            if is_ajax:
                return JsonResponse({'success': True, 'message': success_msg})
            messages.success(request, success_msg)

        elif action == 'add_custom_event':
            # Ajouter un evenement personnalise
            minute = request.POST.get('event_minute')
            description = request.POST.get('event_description')
            
            if not minute or not description:
                error_msg = "Veuillez saisir la minute et la description de l'evenement."
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_final_match_control', final_match_pk=final_match_pk)
            
            try:
                minute = int(minute)
                if minute < 0 or minute > 120:
                    raise ValueError
            except ValueError:
                error_msg = 'La minute doit être un nombre entre 0 et 120.'
                if is_ajax:
                    return JsonResponse({'success': False, 'error': error_msg})
                messages.error(request, error_msg)
                return redirect('admin_final_match_control', final_match_pk=final_match_pk)
            
            FinalMatchEvent.objects.create(
                final_match=final_match,
                type='custom',
                minute=minute,
                description=description.strip(),
            )
            live_state.elapsed_time = minute * 60
            live_state.save(update_fields=['elapsed_time'])
            success_msg = f'Événement ajouté : "{description}" à la {minute}e minute.'
            if is_ajax:
                return JsonResponse({'success': True, 'message': success_msg})
            messages.success(request, success_msg)
        
        if is_ajax:
            return JsonResponse(serialize_match())
        
        return redirect('admin_final_match_control', final_match_pk=final_match_pk)
    
    # Recuperer les evenements du match
    events = final_match.events.all()
    
    context = {
        'final_match': final_match,
        'live_state': live_state,
        'current_elapsed_minute': get_final_match_elapsed_minute(final_match, live_state),
        'team_a_players': final_match.team_a.original_team.players.all() if final_match.team_a.original_team else [],
        'team_b_players': final_match.team_b.original_team.players.all() if final_match.team_b.original_team else [],
        'events': events,
        'minutes': list(range(0, 121)),
    }
    return render(request, 'admin_final_match_detail.html', context)






