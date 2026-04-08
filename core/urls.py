from django.urls import path
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Dashboard
    path('dashboard/', views.dashboard_home, name='dashboard_home'),
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/admin/login/', views.admin_login, name='admin_login'),
    path('dashboard/admin/logout/', views.admin_logout, name='admin_logout'),
    path('dashboard/admin/schedule-match/', views.admin_schedule_match, name='admin_schedule_match'),
    path('dashboard/admin/schedule-match/<int:match_pk>/confirmation/', views.match_scheduled_confirmation, name='match_scheduled_confirmation'),
    path('dashboard/admin/match/<int:match_pk>/', views.admin_match_control, name='admin_match_control'),
    path('dashboard/admin/match/<int:match_pk>/edit/', views.admin_match_edit_info, name='admin_match_edit_info'),
    path('dashboard/match/<int:match_pk>/', views.match_live_view, name='match_live_view'),

    # API
    path('api/match/<int:match_pk>/live/', views.api_match_live_state, name='api_match_live_state'),
    path('api/public/match/<int:match_pk>/live/', views.api_match_live_state_public, name='api_match_live_state_public'),
    path('api/dashboard/admin/', views.api_dashboard_data, name='api_dashboard_data'),
    path('api/dashboard/admin/create_match/', views.api_dashboard_create_match, name='api_dashboard_create_match'),
    path('api/dashboard/admin/delete_matches/', views.api_dashboard_delete_matches, name='api_dashboard_delete_matches'),
    path('api/dashboard/public/', views.api_dashboard_data_public, name='api_dashboard_data_public'),

    # Admin panel
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/teams/', views.admin_team_management, name='admin_team_management'),
    path('admin-dashboard/publications/', views.admin_publications_list, name='admin_publications_list'),
    path('admin-dashboard/publications/create/', views.admin_publication_create, name='admin_publication_create'),
    path('admin-dashboard/publications/<int:publication_pk>/edit/', views.admin_publication_edit, name='admin_publication_edit'),
    path('admin-dashboard/publications/<int:publication_pk>/delete/', views.admin_publication_delete, name='admin_publication_delete'),

    # Finals management
    path('admin-dashboard/finals/', views.admin_finals_list, name='admin_finals_list'),
    path('admin-dashboard/finals/register/', views.admin_finalist_register, name='admin_finalist_register'),
    path('admin-dashboard/finals/schedule-match/', views.admin_final_match_schedule, name='admin_final_match_schedule'),
    path('admin-dashboard/finals/match/<int:final_match_pk>/', views.admin_final_match_control, name='admin_final_match_control'),

    # Teams and players
    path('teams/', views.team_list, name='team_list'),
    path('teams/inscription/', views.registration_policy, name='registration_policy'),
    path('teams/inscription/download-pdf/', views.download_registration_policy_pdf, name='download_registration_policy_pdf'),
    path('teams/<int:pk>/', views.team_detail, name='team_detail'),
    path('teams/<int:pk>/players/', views.admin_team_players_management, name='team_players_management'),
    path('teams/<int:team_pk>/players/add/', views.admin_add_player_to_team, name='add_player_to_team'),
    path('teams/<int:team_pk>/players/<int:player_pk>/delete/', views.admin_delete_player, name='delete_player'),
    path('teams/register/', views.admin_register_team, name='register_team'),
    path('players/<int:pk>/', views.player_detail, name='player_detail'),

    # Matches and competition
    path('matches/', views.match_list, name='match_list'),
    path('classification/', views.classification, name='classification'),
    path('actu/', views.actu_page, name='actu'),

    # News
    path('news/', views.news_list, name='news_list'),
    path('news/<int:pk>/', views.news_detail, name='news_detail'),

    # Regulations
    path('regulations/', views.regulations, name='regulations'),
    path('regulations/download-pdf/', views.download_regulations_pdf, name='download_regulations_pdf'),

    # Matches hub
    path('matchs/', views.matches_overview, name='matches_overview'),
    path('gallery/', views.gallery, name='gallery'),
]
