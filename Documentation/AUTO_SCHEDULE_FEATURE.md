# 🤖 Génération Automatique des Matchs de Poule

## 📋 Vue d'ensemble

Dès qu'une poule atteint ses **5 équipes**, les matchs se génèrent **automatiquement** sans intervention manuelle.

---

## 🎯 Fonctionnement

### Avant
```
Admin enregistre équipe 1 → Rien ne se passe
Admin enregistre équipe 2 → Rien ne se passe
Admin enregistre équipe 3 → Rien ne se passe
Admin enregistre équipe 4 → Rien ne se passe
Admin enregistre équipe 5 → !command generate_schedule (manuel)
```

### Maintenant ✨
```
Admin enregistre équipe 1 → 📍 Poule A: 1/5 équipes
Admin enregistre équipe 2 → 📍 Poule A: 2/5 équipes
Admin enregistre équipe 3 → 📍 Poule A: 3/5 équipes
Admin enregistre équipe 4 → 📍 Poule A: 4/5 équipes
Admin enregistre équipe 5 → ✅ GÉNÉRATION AUTOMATIQUE!
                            🎯 10 matchs créés!
```

---

## 🏆 Poules et Équipes

### Structure
```
Poule A (5 équipes) ──→ 10 matchs
Poule B (5 équipes) ──→ 10 matchs
Poule C (5 équipes) ──→ 10 matchs
Poule D (5 équipes) ──→ 10 matchs
────────────────────────────────
TOTAL: 20 équipes ──→ 40 matchs
```

### Calcul des Matchs (Round-Robin)
- **Formule:** `n × (n-1) / 2` où `n = 5 équipes`
- **Résultat:** `5 × 4 / 2 = 10 matchs par poule`
- **Distribution:** Chaque équipe joue 4 matchs (contre les 4 autres)

---

## 📅 Calendrier Automatique

### Planification des Matchs

**Début:** Vendredi 25 avril 2026 à 16:00 (TZ: Douala)

```
SEMAINE 1 (25-27 avril)
├─ Poule A & B
│  ├─ Vendredi 25: Match 1&2 (16:00)
│  ├─ Samedi 26:  Match 3&4 (16:00)
│  └─ Dimanche 27: Match 5 (16:00)
│
├─ Poule C & D
│  └─ Attendent la semaine suivante

SEMAINE 2 (2-4 mai)
├─ Poule C & D
│  ├─ Vendredi 2: Match 1&2 (16:00)
│  ├─ Samedi 3:  Match 3&4 (16:00)
│  └─ Dimanche 4: Match 5 (16:00)
│
├─ Poule A & B
│  └─ Reprennent leurs matchs restants

PATTERN:
- Poules A/B: Semaines 1, 3, 5, ...
- Poules C/D: Semaines 2, 4, 6, ...
```

---

## 🔧 Détails Techniques

### Signal Django (core/signals.py)
```python
@receiver(post_save, sender=Team)
def auto_generate_group_matches(sender, instance, created, **kwargs):
    """Génère les matchs dès que la poule est complète"""
    
    # 1. Vérifier si l'équipe a une poule
    # 2. Compter les équipes dans la poule
    # 3. Si 5 équipes → générer tous les matchs
    # 4. Si < 5 → afficher progression (1/5, 2/5, etc.)
```

### Fonction de Planification (core/utils.py)
```python
def get_match_date_for_group(group_letter, match_index):
    """
    Crée une date appropriée pour chaque match
    
    Paramètres:
    - group_letter: 'A', 'B', 'C' ou 'D'
    - match_index: 0-9 (position du match dans la poule)
    
    Retourne: datetime avec heure et fuseau horaire
    """
```

---

## 📱 Processus Utilisateur

### Pour un Admin

1. **Enregistre une équipe**
   - Remplir: Nom, Ville, Groupe (auto-assigné ou choix)
   - Cliquer "Enregistrer"

2. **Feedback en temps réel**
   ```
   📍 Poule A: 2/5 équipes enregistrées
   ```

3. **À la 5ème équipe**
   ```
   ✅ GÉNÉRATION AUTOMATIQUE DES MATCHS
   📅 Poule A complétée!
   🎯 10 matchs créés
   ⚽ Équipes: Team 1, Team 2, ...
   ```

4. **Matchs disponibles**
   - Visibles dans "Calendrier & Scores"
   - Affectés automatiquement aux stades
   - Prêts à être lancés en direct

---

## 🎬 Workflow Complet

```
ADMIN DASHBOARD
    ↓
"Gestion des Équipes"
    ↓
Remplir: Nom, Ville, Détails
    ↓
Choisir/Accepter Groupe (A/B/C/D)
    ↓
SAUVEGARDER
    ↓
    └─→ SIGNAL DÉCLENCHÉ
        ├─ Vérifie: Combien d'équipes dans ce groupe?
        ├─ Si < 5: Afficher "3/5" (par exemple)
        │
        └─ Si = 5: GÉNÉRATION AUTOMATIQUE
            ├─ Crée 10 matchs (combinaisons 2 par 2)
            ├─ Assigne les dates automatiques
            ├─ Affecte les stades
            └─ Affiche "✅ 10 matchs créés!"
    ↓
RÉSULTAT
├─ Matchs visibles dans Calendrier
├─ Admin peut les gérer
└─ Spectateurs peuvent les suivre (en direct)
```

---

## 📊 Exemple: Création de la Poule A

### Étape 1: Équipe 1 enregistrée
```
[ADMIN] Enregistre: FC Douala
→ Système: Poule A: 1/5 ✓
→ Action: Attendre les 4 suivantes
```

### Étape 2-4: Équipes 2-4 enregistrées
```
[ADMIN] Enregistre: Stade Omnisports
→ Système: Poule A: 2/5 ✓

[ADMIN] Enregistre: FC Canon
→ Système: Poule A: 3/5 ✓

[ADMIN] Enregistre: Aigle FC
→ Système: Poule A: 4/5 ✓
→ Action: Attendre la 5ème
```

### Étape 5: Équipe 5 - DÉCLENCHE L'AUTOMATISATION! 🎯
```
[ADMIN] Enregistre: PWD Bamenda
→ SIGNAL DÉCLENCHÉ!

GÉNÉRATION IMMÉDIATE:
✅ GÉNÉRATION AUTOMATIQUE DES MATCHS
📅 Poule A complétée!
🎯 10 matchs créés

Matchs créés (Round-Robin):
1. FC Douala      vs Stade Omnisports  (25 avril 16:00)
2. FC Douala      vs FC Canon          (26 avril 16:00)
3. FC Douala      vs Aigle FC          (27 avril 16:00)
4. FC Douala      vs PWD Bamenda       (2 mai 16:00)
5. Stade Omnist.  vs FC Canon          (3 mai 16:00)
6. Stade Omnist.  vs Aigle FC          (4 mai 16:00)
7. Stade Omnist.  vs PWD Bamenda       (25 mai 16:00)
8. FC Canon       vs Aigle FC          (26 mai 16:00)
9. FC Canon       vs PWD Bamenda       (27 mai 16:00)
10. Aigle FC      vs PWD Bamenda       (1 juin 16:00)

État: Tous visible dans Calendrier ✓
```

---

## ✅ Vérifications et Tests

### Tester manuellement

```bash
# 1. Vérifier que les signaux sont enregistrés
python manage.py shell
>>> from django.apps import apps
>>> config = apps.get_app_config('core')
>>> print(config)
CoreConfig: core

# 2. Ajouter 5 équipes via la shell
python manage.py shell
>>> from core.models import Team
>>> for i in range(1, 6):
...     Team.objects.create(
...         name=f"Team {i}",
...         city="Douala",
...         group="A"
...     )

# 3. Vérifier que les matchs ont été créés
>>> from core.models import Match
>>> Match.objects.filter(team_a__group='A').count()
10  # ✅ Succès!
```

### Via le Navigateur

1. Allez à `/admin/core/team/`
2. Cliquez "Ajouter une équipe"
3. Remplissez les détails
4. Sélectionnez "Poule A"
5. Cliquez "Enregistrer"
6. Recevez le feedback (progression ou ✅ complet)
7. Vérifiez `/matches/` → Nouveaux matchs visibles



---

## 🔄 Avantages de l'Automatisation

✅ **Zéro erreur manuelle**
- Pas d'oubli de génération
- Pas de doublons de matchs
- Dates garanties correctes

✅ **Feedback en temps réel**
- Admin voit la progression (1/5, 2/5, etc.)
- Signal de complétion quand la poule est prête

✅ **Scalabilité**
- Fonctionne pour toutes les poules (A, B, C, D)
- Peut être adaptée pour plus de poules

✅ **Efficiency**
- Une sauvegarde d'équipe = vérification automatique
- Pas de commande manuelle à mémoriser

---

## ⚙️ Configuration Adaptable

### Modifier le nombre d'équipes par poule

**File:** `core/utils.py` / `core/signals.py`

Chercher:
```python
if count < 5:  # ← Changer ce nombre
```

Exemple pour 4 équipes par poule:
```python
if count < 4:
    print(f"🏟️  Poule {group_letter}: {count}/4 équipes enregistrées")
    return
```

### Modifier les dates de matchs

**File:** `core/signals.py` / `get_match_date_for_group()`

```python
start_date = timezone.datetime(2026, 4, 25, ...)  # ← Date de départ
# Modifier à votre convenance
```

---

## 🐛 Débogage

### Signaux non déclenchés?

**Vérifier:**
1. `core/apps.py` a la méthode `ready()`
2. `import core.signals` est présent
3. Redémarrez le serveur Django

```bash
# Redémarrer
python manage.py runserver
```

### Matchs non créés mais signal déclenché?

**Possibilités:**
1. Vérifier `Match.objects.all().count()` → voir si matchs sont créés
2. Vérifier les logs du serveur
3. Vérifier une équipe n'a pas échoué à être créée

```bash
# Via Django shell
>>> from core.models import Team, Match
>>> teams_a = Team.objects.filter(group='A')
>>> print(f"Teams: {teams_a.count()}")
5
>>> matches = Match.objects.filter(team_a__group='A')
>>> print(f"Matches: {matches.count()}")
10  # ✅ OK
```

---

## 📈 Prochaines Étapes (Optionnel)

1. **Notification Email** - Alerter les admins quand une poule est complète
2. **Webhook** - Appeler une API externe pour statistiques
3. **Affichage UI** - Barre de progression dans l'admin
4. **Logs Détaillés** - Enregistrer chaque génération pour audit

---

**Status:** ✅ Implementation Complète

**Testé:** March 7, 2026
