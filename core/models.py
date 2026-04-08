from django.db import models
from django.utils import timezone


class CompetitionInfo(models.Model):
    name = models.CharField(max_length=200, default='Intercite de PK17')
    logo = models.ImageField(upload_to='competition/logo/', blank=True, null=True)
    banner = models.ImageField(upload_to='competition/banner/', blank=True, null=True)
    start_date = models.DateField(default='2026-04-25')
    end_date = models.DateField(default='2026-06-14')
    location = models.CharField(max_length=200, default='Douala (PK17), Cameroun')
    teams_count = models.IntegerField(default=20)

    def __str__(self):
        return self.name


class Stadium(models.Model):
    name = models.CharField(max_length=200, default='FMSP Stadium')
    city = models.CharField(max_length=100, default='Douala')
    capacity = models.PositiveIntegerField(default=250)

    def __str__(self):
        return f"{self.name} ({self.city})"


class Team(models.Model):
    GROUP_CHOICES = [
        ('A', 'Poule A'),
        ('B', 'Poule B'),
        ('C', 'Poule C'),
        ('D', 'Poule D'),
    ]
    name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    coach_name = models.CharField(max_length=200, blank=True)
    contact_email = models.EmailField(blank=True, null=True)
    group = models.CharField(max_length=1, choices=GROUP_CHOICES, null=True, blank=True)
    registered_at = models.DateTimeField(default=timezone.now)

    # basic stats
    played = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    goals_for = models.IntegerField(default=0)
    goals_against = models.IntegerField(default=0)
    points = models.IntegerField(default=0)

    def goal_difference(self):
        return self.goals_for - self.goals_against

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['registered_at']


class Player(models.Model):
    POSITIONS = [
        ('GK', 'Gardien'),
        ('DF', 'Défenseur'),
        ('MF', 'Milieu'),
        ('FW', 'Attaquant'),
    ]
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='players')
    full_name = models.CharField(max_length=200)
    number = models.IntegerField()
    position = models.CharField(max_length=2, choices=POSITIONS)
    date_of_birth = models.DateField(blank=True, null=True)
    height_cm = models.IntegerField(blank=True, null=True)
    weight_kg = models.IntegerField(blank=True, null=True)
    photo = models.ImageField(upload_to='players/', blank=True, null=True)

    # stats
    goals = models.IntegerField(default=0)
    assists = models.IntegerField(default=0)
    yellow_cards = models.IntegerField(default=0)
    red_cards = models.IntegerField(default=0)
    minutes_played = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.full_name} ({self.team.name})"


class Group(models.Model):
    name = models.CharField(max_length=50)
    teams = models.ManyToManyField(Team, related_name='groups')

    def __str__(self):
        return self.name


class Match(models.Model):
    STATUS_CHOICES = [
        ('upcoming', 'À venir'),
        ('live', 'En cours'),
        ('paused', 'En pause'),
        ('finished', 'Terminé'),
    ]

    date = models.DateTimeField()
    team_a = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='home_matches')
    team_b = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='away_matches')
    score_a = models.IntegerField(blank=True, null=True,default=0)
    score_b = models.IntegerField(blank=True, null=True,default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    stadium = models.ForeignKey(Stadium, on_delete=models.SET_NULL, null=True, blank=True)
    is_return_leg = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def normalize_scores(self):
        if self.status == 'finished':
            self.score_a = 0 if self.score_a is None else self.score_a
            self.score_b = 0 if self.score_b is None else self.score_b

    def save(self, *args, **kwargs):
        self.normalize_scores()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.team_a} vs {self.team_b} - {self.date.date()}"


class MatchLiveState(models.Model):
    PERIOD_CHOICES = [
        (1, 'Première mi-temps'),
        (2, 'Deuxième mi-temps'),
    ]

    match = models.OneToOneField(Match, on_delete=models.CASCADE, related_name='live_state')
    is_running = models.BooleanField(default=False)
    elapsed_time = models.IntegerField(default=0)
    current_period = models.IntegerField(choices=PERIOD_CHOICES, default=1)
    current_score_a = models.IntegerField(default=0)
    current_score_b = models.IntegerField(default=0)
    started_at = models.DateTimeField(blank=True, null=True)
    paused_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Live state for {self.match}"


    def __str__(self):
        return f"Live state for {self.match}"



class News(models.Model):
    CATEGORIES = [
        ('summary', 'Résumé de match'),
        ('interview', 'Interview'),
        ('injury', 'Blessure'),
        ('suspension', 'Suspension'),
        ('press', 'Conférence de presse'),
    ]
    title = models.CharField(max_length=200)
    content = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORIES)
    created_at = models.DateTimeField(auto_now_add=True)
    match = models.ForeignKey(Match, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    image = models.ImageField(upload_to='gallery/images/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.caption or f"Image {self.pk}"


class GalleryVideo(models.Model):
    title = models.CharField(max_length=200)
    video_url = models.URLField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Event(models.Model):
    """Événement pendant un match"""
    EVENT_TYPES = [
        ('goal', 'But'),
        ('yellow_card', 'Carton jaune'),
        ('red_card', 'Carton rouge'),
        ('substitution', 'Remplacement'),
        ('custom', 'Événement personnalisé'),
    ]
    
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='events')
    type = models.CharField(max_length=20, choices=EVENT_TYPES)
    minute = models.IntegerField(default=0)
    player = models.ForeignKey(Player, on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    assistant = models.ForeignKey(Player, on_delete=models.SET_NULL, null=True, blank=True, related_name='assist_events')
    description = models.TextField(blank=True, null=True)  # Pour les événements personnalisés
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    
    def get_type_display(self):
        return dict(self.EVENT_TYPES)[self.type]
    
    def __str__(self):
        if self.type == 'custom' and self.description:
            return f"{self.match} - {self.description} ({self.minute}')"
        return f"{self.match} - {self.get_type_display()} ({self.minute}')"
    
    class Meta:
        ordering = ['minute', 'created_at']


class FinalMatchEvent(models.Model):
    """Événement pendant un match de phase finale"""
    EVENT_TYPES = [
        ('goal', 'But'),
        ('yellow_card', 'Carton jaune'),
        ('red_card', 'Carton rouge'),
        ('substitution', 'Remplacement'),
        ('custom', 'Événement personnalisé'),
    ]
    
    final_match = models.ForeignKey('FinalMatch', on_delete=models.CASCADE, related_name='events')
    type = models.CharField(max_length=20, choices=EVENT_TYPES)
    minute = models.IntegerField(default=0)
    team = models.CharField(max_length=1, choices=[('A', 'Équipe A'), ('B', 'Équipe B')], null=True, blank=True)
    player_name = models.CharField(max_length=200, blank=True, null=True)  # Nom du joueur
    assistant_name = models.CharField(max_length=200, blank=True, null=True)  # Nom de l'assistant
    description = models.TextField(blank=True, null=True)  # Pour les événements personnalisés
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    
    def get_type_display(self):
        return dict(self.EVENT_TYPES)[self.type]
    
    def __str__(self):
        if self.type == 'custom' and self.description:
            return f"{self.final_match} - {self.description} ({self.minute}')"
        return f"{self.final_match} - {self.get_type_display()} ({self.minute}')"
    
    class Meta:
        ordering = ['minute', 'created_at']


class Publication(models.Model):
    """Publication/Annonce sur le tournoi"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='publications/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-published_at', '-created_at']
    
    def __str__(self):
        return self.title


class FinalistTeam(models.Model):
    """Équipe finaliste - hérite des attributs de Team"""
    name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    coach_name = models.CharField(max_length=200, blank=True)
    contact_email = models.EmailField(blank=True, null=True)
    group = models.CharField(max_length=1, choices=Team.GROUP_CHOICES, null=True, blank=True)
    registered_at = models.DateTimeField(default=timezone.now)

    # basic stats
    played = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    goals_for = models.IntegerField(default=0)
    goals_against = models.IntegerField(default=0)
    points = models.IntegerField(default=0)

    # Lien vers l'équipe originale
    original_team = models.OneToOneField(Team, on_delete=models.CASCADE, related_name='finalist_team')

    def __str__(self):
        return f"{self.name} (Finaliste)"


class FinalMatch(models.Model):
    ROUND_CHOICES = [
        ('playoff', 'Match de barrage'),
        ('round_of_16', 'Huitième de finale'),
        ('quarter_final', 'Quart de finale'),
        ('semi_final', 'Demi-finale'),
        ('third_place', 'Match pour la 3e place'),
        ('final', 'Finale'),
    ]

    STATUS_CHOICES = [
        ('upcoming', 'À venir'),
        ('live', 'En cours'),
        ('paused', 'En pause'),
        ('finished', 'Terminé'),
    ]

    team_a = models.ForeignKey(FinalistTeam, on_delete=models.CASCADE, related_name='final_matches_as_a')
    team_b = models.ForeignKey(FinalistTeam, on_delete=models.CASCADE, related_name='final_matches_as_b')
    date = models.DateTimeField()
    stadium = models.ForeignKey(Stadium, on_delete=models.SET_NULL, null=True, blank=True)
    round = models.CharField(max_length=30, choices=ROUND_CHOICES, default='quarter_final')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    score_a = models.IntegerField(null=True, blank=True, default=0)
    score_b = models.IntegerField(null=True, blank=True, default=0)
    is_return_leg = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    def normalize_scores(self):
        if self.status == 'finished':
            self.score_a = 0 if self.score_a is None else self.score_a
            self.score_b = 0 if self.score_b is None else self.score_b

    def save(self, *args, **kwargs):
        self.normalize_scores()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.team_a.name} vs {self.team_b.name} - {self.get_status_display()}"


class FinalMatchLiveState(models.Model):
    PERIOD_CHOICES = [
        (1, 'Première mi-temps'),
        (2, 'Deuxième mi-temps'),
    ]

    match = models.OneToOneField(FinalMatch, on_delete=models.CASCADE, related_name='live_state')
    is_running = models.BooleanField(default=False)
    elapsed_time = models.IntegerField(default=0)
    current_period = models.IntegerField(choices=PERIOD_CHOICES, default=1)
    current_score_a = models.IntegerField(default=0)
    current_score_b = models.IntegerField(default=0)
    started_at = models.DateTimeField(blank=True, null=True)
    paused_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Live state for {self.match}"


