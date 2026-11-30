# TP2 — Réponses

**Équipe :** LIBIS 2 · G9 — Aicha Kribi, Wajd Maatoug, Kenza Dous
**Sujet :** Huilerie — planification des livraisons d'olives

> Les questions Q1, Q2 et Q4 à Q6 sont traitées directement dans `docs/` : exigences v2 dans [`docs/exigences.md`](../docs/exigences.md), stories dans [`docs/stories/`](../docs/stories/), et exemples, critères et questions ouvertes de la story principale dans [`US-02`](../docs/stories/US-02-reserver-un-jour-de-livraison.md). Ce fichier répond à Q3, Q7 et Q8, en les adaptant à notre sujet.

## Q3 — Trois User Stories à corriger

| Story | Problème | Correction |
|-------|----------|------------|
| a) « En tant que développeur, je veux créer la table Réservation dans la base de données. » | Ce n'est pas une User Story mais une tâche technique : le développeur n'est pas un utilisateur, le client n'y voit aucune valeur, et la story impose déjà une solution (une table). | La retirer du backlog. Elle deviendra une tâche technique de US-02 au TP4. |
| b) « En tant qu'agriculteur, je veux gérer mes réservations. » | « Gérer » est trop vague : la story est trop grosse et n'a pas de bénéfice. | La découper : réserver un jour (US-02), voir mes réservations (US-04), annuler une réservation (US-03). La modification de la quantité est exclue par R3 : on annule et on réserve à nouveau. |
| c) « En tant qu'utilisateur, je veux recevoir un SMS de rappel la veille afin d'être informé. » | Le client n'a pas encore décidé pour le SMS de rappel (R8). « Utilisateur » ne dit pas qui : agriculteur, agent de pesée ? | Ne pas l'ajouter au backlog. La garder dans les « Questions ouvertes » de `docs/exigences.md` jusqu'à la réponse du client. |

## Q7 — Priorités

| Priorité | Stories | Justification |
|----------|---------|---------------|
| Must (5 sur 14) | US-01, US-02, US-07, US-08, US-09 | R9 : l'essentiel est de réserver un jour sans dépasser la capacité du moulin et de sanctionner les livraisons très incomplètes. Pour sanctionner, il faut enregistrer les pesées (US-07) et les absences (US-08). |
| Should | US-03, US-04, US-05, US-06, US-10, US-12 | Elles sont utiles dès le début, mais la première version peut démarrer sans elles. |
| Could | US-11, US-13 | Elles servent à corriger ou à analyser après coup : utiles si le temps le permet. |
| Won't | US-14 | R7 : le paiement en ligne n'est pas dans la première version. La story reste au backlog pour ne pas être oubliée. |

Il n'y a pas plus de la moitié des stories en Must (5 sur 14).

**Priorité de « Ajouter un agriculteur »** (l'équivalent de « Ajouter une salle » dans notre sujet) : cette story n'est pas dans notre backlog. D'après R9, la liste des agriculteurs, adhérents compris, est importée du registre de l'huilerie, donc la première version peut fonctionner sans écran d'ajout. Si on l'ajoutait, elle serait en Could.

## Q8 — Stories prêtes

Une story est prête si elle a une priorité, au moins 2 critères d'acceptation et aucune question ouverte qui empêche de commencer.

**Seule US-02 est prête.** Elle a 10 critères d'acceptation, et ses deux questions ouvertes (lignes 27 et 28) ont une hypothèse : elles ne bloquent pas le début du travail.

| Stories pas prêtes | Ce qui leur manque |
|--------------------|--------------------|
| US-01 | Un seul critère d'acceptation (il en faut au moins 2). |
| US-03 à US-13 | Aucun critère d'acceptation (« à écrire au raffinement »). |
| US-14 | Story Won't, hors version 1 : elle n'a pas à être prête. |

Ce n'est pas un problème que la plupart des stories ne soient pas prêtes : au TP4, on ne mettra dans le sprint que ce qui est prêt. Écrire les critères des stories suivantes, c'est le travail du prochain raffinement.
