# 🏅 Guide Rapide - Système de Matchs en Direct

## ✅ Vérification Pré-lancement

### 1. Vérifier les Admin Existants
```bash
python manage.py shell
>>> from django.contrib.auth.models import User
>>> admins = User.objects.filter(is_staff=True)
>>> for admin in admins:
...     print(f"- {admin.username} (staff: {admin.is_staff})")
```

### 2. Créer un Admin (si nécessaire)
```bash
python manage.py createsuperuser
# Remplissez : username, email, password
# Vérifiez que is_staff est True
```

### 3. Générer des Matchs pour Aujourd'hui
```bash
python manage.py shell
>>> from core.models import Match, Team
>>> from datetime import datetime, timedelta
>>> from django.utils import timezone

# Récupérer deux équipes
>>> teams = Team.objects.all()[:2]
>>> if len(teams) == 2:
...     match = Match.objects.create(
...         team_a=teams[0],
...         team_b=teams[1],
...         date=timezone.now() + timedelta(hours=1),
...         status='upcoming'
...     )
...     print(f"Match créé: {match}")
```

---

## 🎯 Accès aux Fonctionnalités

### Pour les Administrateurs :

1. **Allez sur :** `http://localhost:8000/dashboard/`
2. **Cliquez sur :** "Connexion Admin"
3. **Entrez vos identifiants :** username + password
4. **Accédez à :** `http://localhost:8000/dashboard/admin/matches/`
5. **Sélectionnez un match** et cliquez pour le gérer

### Pour les Spectateurs :

1. **Allez sur :** `http://localhost:8000/dashboard/`
2. **Cliquez sur :** "Suivi en Direct" ou sélectionnez un match
3. **Regardez le match en direct** (pas de login requis)

---

## 🎮 Simulation d'un Match

### Avant le Match
```
Équipe A: Nouveau Quartier vs Équipe B: Velodrome City
Heure: 14h00
Stade: FMSP Stadium
```

### Actions Admin (ordre recommandé)

1. **Lancer le direct** 🔴
   - Clique sur "Lancer le direct"
   - Le chronomètre démarre (0:00)
   - Le match passe en direct

2. **10ème minute** ⚽
   - But pour Équipe A
   - Score: 1-0

3. **25ème minute** 🟨
   - Carton jaune pour un joueur d'Équipe B

4. **38ème minute** ⚽
   - But pour Équipe A
   - Score: 2-0

5. **45ème minute** (Mi-temps)
   - À 45:00, le système peut être mis en pause
   - Affichage "Mi-temps"

6. **Reprendre** ▶️
   - Cliquez "Reprendre" pour la 2ème mi-temps
   - Le chronomètre repart de 45:00

7. **60ème minute** ⚽
   - But pour Équipe B
   - Score: 2-1

8. **90ème minute** (Fin)
   - Cliquez "Terminer le match"
   - Enregistrement automatique :
     - Points attribués (Équipe A: 3, Équipe B: 0)
     - Classement mis à jour
     - Stats joueurs enregistrées

### Vue Spectateurs (pendant ce temps)

- Chaque action apparaît instantanément
- Le score s'actualise en live
- Le chronomètre avance chaque seconde
- L'historique des événements se remplit

---

## 📊 Vérification des Données

### Après un Match

```bash
python manage.py shell
>>> from core.models import Match, Team, Player
>>> match = Match.objects.latest('created_at')

# Vérifier le score final
>>> print(f"Score: {match.score_a} - {match.score_b}")

# Vérifier les points attribués
>>> print(f"Équipe A points: {match.team_a.points}")
>>> print(f"Équipe B points: {match.team_b.points}")

# Vérifier les événements enregistrés
>>> print(f"Événements: {match.events.count()}")
>>> for event in match.events.all():
...     print(f"  - {event.minute}' {event.get_event_type_display()}")

# Vérifier les stats des joueurs
>>> for player in match.team_a.players.all():
...     if player.goals or player.yellow_cards:
...         print(f"{player.full_name}: {player.goals}G {player.yellow_cards}Y")
```

---

## 🔧 Troubleshooting

### Le chronomètre ne s'affiche pas
- Vérifiez que JavaScript est activé
- Rafraîchissez la page
- Vérifiez la console (F12) pour les erreurs

### Les données ne se mettent à jour
- Vérifiez que `is_running = True` dans `MatchLiveState`
- Assurez-vous que le match a le statut `'live'`
- Vérifiez que les événements sont créés dans la BD

### Login admin ne fonctionne pas
- Vérifiez les identifiants
- Assurez-vous que `user.is_staff = True`
- Vérifiez que la session n'a pas expiré

### Les points ne sont pas attribués
- Assurez-vous de cliquer "Terminer le match"
- Vérifiez que `match.status = 'finished'`
- Vérifiez les logs Django pour les erreurs

---

## 🚀 Déploiement en Production

Avant le lancement défininitif :

1. ✅ Configurer `DEBUG = False` dans `settings.py`
2. ✅ Configurer `ALLOWED_HOSTS`
3. ✅ Paramétrer les URLs de base (STATIC_URL, MEDIA_URL)
4. ✅ Créer des sauvegardes de la base de données
5. ✅ Tester avec plusieurs utilisateurs simultanément
6. ✅ Mettre en place un système de logs

---

## 📈 Performance

- Le système supporte ~50 événements/match
- Les rafraîchissements toutes les 5 secondes sont optimisés
- La charge serveur est faible (pas de WebSocket, simple polling)
- Base de données : SQLite (OK pour tournoi local)

---

## 💡 Améliorations Futures Possibles

- [ ] Ajouter des statistiques en temps réel (possession, passes)
- [ ] Système d'alertes/notifications pour les spectateurs
- [ ] Replay vidéo des événements clés
- [ ] Vote pour meilleur joueur
- [ ] Intégration avec les réseaux sociaux
- [ ] WebSocket pour vrais temps réel (sans polling)
- [ ] Statistiques avancées par joueur

---

## 🎓 Documentation Complète

Consultez `LIVE_MATCH_SYSTEM.md` pour la documentation détaillée.
