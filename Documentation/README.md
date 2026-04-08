# 🏆 Intercité de PK17 — Système de Gestion des Matchs en Direct

> **⚽ Système complet de gestion de tournois de football avec suivi en temps réel**

---

## 📋 À Propos

Plateforme Django complète pour gérer les matchs de l'Intercité de PK17 (Cameroun) incluant :

- ✅ **Tableau de bord centralisé** avec deux modes (Admin/Public)
- ✅ **Gestion des matchs en temps réel** (scores, cartons, chronomètre)
- ✅ **Suivi en direct pour spectateurs** (sans authentification)
- ✅ **Enregistrement automatique** des statistiques et classement
- ✅ **Gestion des équipes et joueurs** (poules A/B/C/D)
- ✅ **Classification dynamique** mise à jour automatiquement

---

## 🚀 Démarrage Rapide

### 1️⃣ Installation
```bash
python -m venv .venv
source .venv/Scripts/activate  # ou .venv\Scripts\activate sur Windows
pip install -r requirements.txt
```

### 2️⃣ Configuration
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 3️⃣ Lancer le Serveur
```bash
python manage.py runserver
```

### 4️⃣ Créer des Matchs
```bash
python manage.py shell << EOF
from core.models import Match, Team
from django.utils import timezone
from datetime import timedelta

teams = Team.objects.all()[:2]
if len(teams) == 2:
    Match.objects.create(
        team_a=teams[0],
        team_b=teams[1],
        date=timezone.now() + timedelta(hours=1),
        status='upcoming'
    )
EOF
```

### 5️⃣ Accéder au Système
- **Homepage** : http://localhost:8000/
- **Tableau de Bord** : http://localhost:8000/dashboard/
- **Admin Panel** : http://localhost:8000/dashboard/admin/login/

---

## 📊 Fonctionnalités Principales

### 👨‍💼 Administrateur
- Authentification sécurisée (username/password)
- Contrôle des matchs en temps réel
- Lancer le direct avec chronomètre automatique
- Enregistrer buts, cartons, remplacements
- Gestion des mi-temps

### 👥 Spectateurs
- Suivi en direct sans authentification
- Rafraîchissement automatique (5 secondes)
- Historique complet des événements
- Scores et chronomètre en temps réel

### 📈 Système Automatique
- Calcul des points (3-1-0)
- Mise à jour du classement
- Statistiques des joueurs (buts, cartons, passes)
- Classement par poule (A, B, C, D)

---

## 🎮 Utilisation

### Mode Admin
1. Allez à `/dashboard/admin/login/`
2. Entrez vos identifiants
3. Sélectionnez un match
4. Cliquez "Lancer le direct"
5. Enregistrez les événements
6. Cliquez "Terminer" pour sauvegarder

### Mode Spectateurs
1. Allez à `/dashboard/`
2. Choisissez un match
3. Regardez le match en direct
4. Tout se met à jour automatiquement

---

## 📁 Routes Principales

| URL | Description |
|-----|------------|
| `/` | Page d'accueil |
| `/dashboard/` | Tableau de bord (accueil) |
| `/dashboard/admin/login/` | Connexion administrateur |
| `/dashboard/admin/matches/` | Liste des matchs (admin) |
| `/dashboard/admin/match/<id>/` | Contrôle du match (admin) |
| `/dashboard/match/<id>/` | Suivi en direct (public) |
| `/teams/` | Liste des équipes |
| `/teams/<id>/` | Détails équipe |
| `/matches/` | Calendrier des matchs |
| `/classification/` | Classement par poule |

---

## 📚 Documentation

- **[LIVE_MATCH_SYSTEM.md](LIVE_MATCH_SYSTEM.md)** — Documentation complète du système
- **[QUICK_START.md](QUICK_START.md)** — Guide de démarrage rapide
- **[CHANGELOG.md](CHANGELOG.md)** — Résumé des changements
- **[SYSTEM_MAP.txt](SYSTEM_MAP.txt)** — Visualisation ASCII du flux

---

## 🔧 Vérification du Système

```bash
# Vérifier tous les composants
python check_system.py

# Ou manuellement
python manage.py check
```

---

## 💻 Stack Technique

- **Backend** : Django 6.0 + DRF
- **Frontend** : HTML5 + Tailwind CSS + JavaScript
- **Base de données** : SQLite (développement)
- **Temps réel** : Polling JavaScript (5s)

---

## 📋 Modèles de Données

```
Team (Équipes)
├─ 4 Poules (A, B, C, D)
├─ Statistiques (wins/draws/losses/points)
└─ Players (max 15/équipe)

Player (Joueurs)
├─ Profil (nom, numéro, poste)
├─ Statistiques (buts/cartons/passes)
└─ Photos

Match (Matchs)
├─ 2 équipes, date, score
├─ MatchLiveState (état en direct)
└─ MatchEvent (événements du match)

MatchLiveState (État en Direct)
├─ Chronomètre (temps écoulé)
├─ Scores actuels
└─ Période (1ère ou 2ème mi-temps)

MatchEvent (Événements)
├─ But, Carton, Remplacement
├─ Minute, joueur, équipe
└─ Passes décisives
```

---

## 🎯 Workflow Complet

```
1. Créer Match → Status: "upcoming"
2. Admin lance → Status: "live", Chronomètre démarre
3. Admin ajoute événements → MatchEvent créés
4. Spectateurs voient en direct → Auto-refresh 5s
5. Admin termine → Status: "finished", Stats enregistrées
6. Classification mise à jour → Points attribués
```

---

## 🔒 Sécurité

- ✅ Authentification Django pour admin
- ✅ Vérification `user.is_staff` obligatoire
- ✅ CSRF tokens sur tous les formulaires
- ✅ Page public accessible à tous
- ✅ API JSON protégée par `@login_required`

---

## 📊 Statistiques Supportées

- **Équipes** : Matchs joués, Victoires/Nuls/Défaites, Points, Buts
- **Joueurs** : Buts marqués, Cartons reçus, Passes décisives
- **Matchs** : Scores, Événements, Chronologie

---

## 🚀 Prêt pour Production ?

Avant le déploiement en production :

```python
# settings.py
DEBUG = False
ALLOWED_HOSTS = ['votredomaine.com']
SECRET_KEY = 'votre-clé-secrète-sécurisée'
```

Utiliser `gunicorn` ou `uvicorn` :
```bash
gunicorn intercite_pk17.wsgi
```

---

## 📞 Support & Questions

### Commandes Utiles
```bash
# Créer 20 équipes de test
python manage.py shell -c "from core.models import Team; [Team.objects.get_or_create(name=f'Equipe {i}', city='Douala') for i in range(1,21)]"

# Générer automatiquement les poules
python manage.py generate_pools

# Générer automatiquement le calendrier
python manage.py generate_schedule

# Vérifier la configuration
python manage.py check

# Lancer les tests
python manage.py test
```

### Créer un Administrateur Supplémentaire
```bash
python manage.py createsuperuser
```

---

## ✅ Status: OPÉRATIONNEL 🎉

Le système est complet, testé et prêt pour l'utilisation!

**Bon tournoi! ⚽🏆**

---

**Dernière mise à jour:** Mars 2026
**Version:** 1.0.0
- `/gallery/` photo/video gallery
- `/regulations/` competition rules
- `/admin/` admin interface
- `/api/` REST API endpoints for teams/players/matches

