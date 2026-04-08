# Guide d'utilisation - Interface Admin Matchs

## Résumé des changements

Vous avez maintenant une interface complète pour gérer les matchs programmés de votre tournoi de football. Voici comment ça fonctionne:

## 📋 Liste des Matchs par Semaine (Dashboard Admin)

### Accès
- URL: `/admin-dashboard/`
- Affiche tous les matchs programmés, organisés par semaine

### Fonctionnalités
1. **Statistiques principales** - En haut de la page:
   - Total des équipes enregistrées
   - Total des joueurs
   - Matchs programmés
   - Matchs terminés
   - Barre de progression du tournoi

2. **Matchs groupés par semaine** - Section centrale:
   - Chaque correspond à une semaine du tournoi
   - Affiche les dates de début et fin de la semaine
   - Cartes pour chaque match avec:
     - État du match (À venir, En direct, Pause, Terminé)
     - Heure du match
     - Logos et noms des équipes
     - Score (s'il est disponible)
     - Stade (si défini)

3. **Interaction**:
   - Cliquez sur une carte de match pour accéder **au contrôle du match**

## ⚙️ Modification des Informations du Match

### Accès
- Depuis la page de contrôle du match, cliquez sur le bouton **"⚙️ Modifier les infos"**
- URL: `/dashboard/admin/match/<id>/edit/`

### Informations modifiables
1. **Date et heure** - Le moment du match
2. **Score équipe A** - Buts marqués par l'équipe A
3. **Score équipe B** - Buts marqués par l'équipe B
4. **État du match**:
   - 📋 À venir - Match non encore commencé
   - 🔴 En direct - Match en cours de lecture
   - ⏸️ Pause - Match arrêté temporairement
   - ✅ Terminé - Match finalisé

5. **Stade** - Lieu où se dispute le match

### Actions
- **Enregistrer les modifications** - Sauvegarde les changements
- **Annuler** - Retour à la page de contrôle sans modifications

## 🎮 Contrôle du Match

### Accès
- Depuis le dashboard, cliquez sur une carte de match
- URL: `/dashboard/admin/match/<id>/`

### Actions disponibles
1. **Gestion du match**:
   - 🔴 Lancer le direct - Démarrer le match
   - ⏸️ Pause - Mettre le match en pause
   - ▶️ Reprendre - Continuer après une pause
   - ✅ Terminer - Finaliser le match

2. **Pour l'équipe A** (colonne gauche):
   - ⚽ Ajouter un but
   - 🟨 Carton jaune
   - 🟥 Carton rouge
   - 🔄 Remplacement

3. **Pour l'équipe B** (colonne droite):
   - ⚽ Ajouter un but
   - 🟨 Carton jaune
   - 🟥 Carton rouge
   - 🔄 Remplacement

4. **Chronomètre** (colonne centrale):
   - Affiche le temps écoulé
   - Affiche la période en cours
   - Liste des événements du match

## 📊 Flux de travail recommandé

1. **Avant le match**:
   - Allez au dashboard (`/admin-dashboard/`)
   - Vérifiez tous les matchs programmés
   - Cliquez sur un match pour access au contrôle
   - Cliquez sur "Modifier les infos" pour corriger les détails si nécessaire

2. **Pendant le match**:
   - Restez dans la page de contrôle du match
   - Lancez le direct avec le bouton 🔴
   - Enregistrez les buts, cartons, etc. au fur et à mesure
   - Mettez en pause si nécessaire
   - Terminez le match à la fin

3. **Après le match**:
   - Le match apparaît automatiquement dans la section "Derniers matchs"
   - Les statistiques des équipes sont mises à jour automatiquement
   - Allez au dashboard pour voir la progression

## 💡 Astuce
- Les matchs groupés par semaine vous permettent de voir tous les matchs en un coup d'œil
- Les statistiques se mettent à jour automatiquement après chaque match terminé
- Tous les changements sont sauvegardés immédiatement

## 🔧 Nécessite une authentification
- Vous devez être connecté en tant qu'administrateur pour accéder à ces pages
- URL de connexion: `/dashboard/admin/login/`

---

**Version**: 1.0
**Date**: 2026-03-27
