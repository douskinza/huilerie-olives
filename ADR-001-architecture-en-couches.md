# ADR-001 — Architecture en couches (monolithe)

*(Reconstitué d'après l'énoncé du TP3 : remplacez-le par le fichier du dossier de départ du prof s'il est différent.)*

## Contexte
Le système de planification des livraisons d'olives doit appliquer de nombreuses règles métier (RM-01 à RM-18) et rester simple à tester.

## Décision
Un monolithe en couches :
- **API** : reçoit les requêtes HTTP et renvoie les réponses (code, message).
- **Service** : applique les règles métier (RM, REQ).
- **Dépôt** : lit et enregistre les données.
- **Base de données** : stocke les agriculteurs, les jours, les réservations, les pesées et les pénalités.

Chaque couche n'appelle que la couche juste en dessous.

## Solutions écartées
- Règles métier dans l'API : elles seraient mélangées à HTTP et difficiles à tester seules.
- Plusieurs services séparés : trop lourd pour la taille du projet.

## Conséquences
- Les règles se testent sans HTTP (TP4).
- Les diagrammes de séquence ne montrent aucun message de l'API vers le Dépôt, ni de l'utilisateur vers le Dépôt.
