from django.contrib import admin
from .models import CompetitionInfo, Stadium, Team, Player, Group, Match, News, GalleryImage, GalleryVideo
from .models import FinalistTeam, FinalMatch


@admin.register(CompetitionInfo)
class CompetitionInfoAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'location', 'teams_count')


@admin.register(Stadium)
class StadiumAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'capacity')


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'coach_name', 'points')
    search_fields = ('name', 'city')


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'team', 'number', 'position')
    list_filter = ('position', 'team')


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name',)
    filter_horizontal = ('teams',)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('date', 'team_a', 'team_b', 'score_a', 'score_b', 'status')
    list_filter = ('status',)


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'created_at', 'match')
    list_filter = ('category',)


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ('caption', 'uploaded_at')


@admin.register(GalleryVideo)
class GalleryVideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_at')

@admin.register(FinalistTeam)
class FinalistTeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'group', 'wins', 'draws', 'losses', 'points')
    search_fields = ('name', 'city', 'coach_name')
    list_filter = ('group',)


@admin.register(FinalMatch)
class FinalMatchAdmin(admin.ModelAdmin):
    list_display = ('team_a', 'team_b', 'round', 'date', 'stadium', 'status', 'score_a', 'score_b')
    list_filter = ('round', 'status', 'stadium')
    search_fields = ('team_a__name', 'team_b__name')
    date_hierarchy = 'date'

