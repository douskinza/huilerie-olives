# US-02 — Réserver un jour de livraison

En tant qu'agriculteur, je veux réserver un jour de livraison avec la quantité d'olives prévue
afin d'être sûr que le moulin pourra traiter ma récolte ce jour-là.

**Exigences liées :** REQ-F-02, REQ-F-05, REQ-F-06, RM-01, RM-02, RM-03, RM-04, RM-05, RM-06, RM-07, RM-09, RM-10, RM-12, RM-13

**Contrat d'API :** `POST /reservations` (voir `docs/api/openapi.yaml`) · **Séquence :** `docs/modeles/sequence-reserver.drawio.png`

**Tests :** `tests/test_us02_exemples.py` (un test par exemple, 28 lignes) · `tests/test_us02_criteres.py` (un test par critère, 10 critères)

## Exemples

Situation : nous sommes le lundi 7 décembre 2026 à 10h00 (sauf indication contraire). Capacité normale : 20 000 kg par jour. Chaque demande est étudiée seule, à partir de cette situation.

- Jeudi 10 déc : 18 000 kg déjà réservés par d'autres agriculteurs.
- Vendredi 11 déc : capacité réduite à 12 000 kg (panne), 10 000 kg déjà réservés.
- Amel : agricultrice inscrite, aucune réservation, aucune pénalité.
- Brahim : inscrit, 2 réservations cette semaine (lundi 7 et mardi 8 déc, 1 000 kg chacune).
- Chérif : inscrit, livraison incomplète le lundi 23 nov, donc pénalité jusqu'au mardi 22 déc.
- Dalila : inscrite, a réservé lundi 7 et mercredi 9 déc, puis a annulé celle du mercredi 9.
- Ramzi : inscrit, une réservation le mercredi 9 déc (2 000 kg).
- Salim : commerçant grossiste, non inscrit.
- Tous les autres jours sont vides.

| #  | Demande                                                         | Décision    | Règle                                   | Code HTTP |
|----|-----------------------------------------------------------------|-------------|-----------------------------------------|-----------|
| 1  | Amel, mercredi 9 déc, 3 000 kg                                  | Acceptée    | — (cas normal)                          | 201 |
| 2  | Salim (non inscrit), mercredi 9 déc, 3 000 kg                   | Refusée     | RM-01 : non inscrit                     | 400 |
| 3  | Amel, jeudi 10 déc, 2 000 kg                                    | Acceptée    | RM-04 : total 20 000 kg pile            | 201 |
| 4  | Amel, jeudi 10 déc, 2 001 kg                                    | Refusée     | RM-04 : total 20 001 kg                 | 409 |
| 5  | Amel, vendredi 11 déc, 2 000 kg                                 | Acceptée    | RM-13 : total 12 000 kg pile            | 201 |
| 6  | Amel, vendredi 11 déc, 2 500 kg                                 | Refusée     | RM-13 : dépasse la capacité réduite     | 409 |
| 7  | Amel, samedi 12 déc, 300 kg                                     | Acceptée    | RM-05 et RM-06 : minimum, samedi        | 201 |
| 8  | Amel, samedi 12 déc, 299 kg                                     | Refusée     | RM-05 : moins de 300 kg                 | 400 |
| 9  | Amel, mercredi 9 déc, 5 000 kg                                  | Acceptée    | RM-05 : maximum                         | 201 |
| 10 | Amel, mercredi 9 déc, 5 001 kg                                  | Refusée     | RM-05 : plus de 5 000 kg                | 400 |
| 11 | Amel, mercredi 9 déc, 1 000 kg                                  | Acceptée    | RM-06 : minimum en semaine              | 201 |
| 12 | Amel, mercredi 9 déc, 999 kg                                    | Refusée     | RM-06 : moins de 1 000 kg en semaine    | 400 |
| 13 | Amel, samedi 12 déc, 999 kg                                     | Acceptée    | RM-06 : petits lots le samedi           | 201 |
| 14 | Amel, dimanche 13 déc, 2 000 kg                                 | Refusée     | RM-03 : dimanche                        | 400 |
| 15 | Amel, mardi 8 déc, 2 000 kg, demandée le lundi 7 déc à 11h59    | Acceptée    | RM-07 : avant 12h00                     | 201 |
| 16 | Amel, mardi 8 déc, 2 000 kg, demandée le lundi 7 déc à 12h00    | Refusée     | RM-07 : 12h00 précises = fermé          | 400 |
| 17 | Amel, lundi 14 déc, 2 000 kg                                    | Acceptée    | RM-10 : 7 jours à l'avance              | 201 |
| 18 | Amel, mardi 15 déc, 2 000 kg                                    | Refusée     | RM-10 : 8 jours à l'avance              | 409 |
| 19 | Brahim, jeudi 10 déc, 1 500 kg                                  | Refusée     | RM-09 : 3e réservation de la semaine    | 409 |
| 20 | Brahim, lundi 14 déc, 1 500 kg                                  | Acceptée    | RM-09 : nouvelle semaine                | 201 |
| 21 | Chérif, vendredi 11 déc, 1 500 kg                               | Refusée     | RM-12 : pénalité, plus de 1 000 kg      | 409 |
| 22 | Chérif, vendredi 11 déc, 1 000 kg                               | Acceptée    | RM-12 : 1 000 kg n'est pas « plus de »  | 201 |
| 23 | Chérif, mercredi 23 déc, 3 000 kg, demandée le mardi 22 déc à 10h00 | Refusée | RM-12 : dernier jour de pénalité        | 409 |
| 24 | Chérif, jeudi 24 déc, 3 000 kg, demandée le mercredi 23 déc à 10h00 | Acceptée | RM-12 : pénalité terminée               | 201 |
| 25 | Amel, samedi 30 janv 2027, 500 kg, demandée le lundi 25 janv 2027 | Acceptée  | RM-03 : dernier jour de la saison       | 201 |
| 26 | Amel, lundi 1er fév 2027, 2 000 kg, demandée le lundi 25 janv 2027 | Refusée  | RM-03 : hors saison                     | 400 |
| 27 | Dalila, jeudi 10 déc, 1 500 kg                                  | À confirmer | Question ouverte (annulée comptée ?)    | 201 si l'hypothèse est retenue |
| 28 | Ramzi, mercredi 9 déc, 1 000 kg                                 | À confirmer | Question ouverte (2 réservations/jour ?)| 201 si l'hypothèse est retenue |

**Choix des codes HTTP.** 400 : la demande enfreint une règle quel que soit l'état du moulin (jour, saison, quantité, délai de la veille, agriculteur non inscrit) ; la renvoyer telle quelle donnera toujours 400. 409 : la demande est correcte, mais l'état actuel l'empêche (capacité, pénalité, 2 livraisons, trop à l'avance) ; elle peut réussir plus tard. Cas piège : la ligne 18 (8 jours à l'avance) est un 409, car la même demande sera acceptée dans 1 jour ; la ligne 16 (12h00 passée) est un 400, car elle ne sera jamais acceptée.

## Critères d'acceptation

- [x] Étant donné qu'Amel est inscrite et n'a aucune réservation, quand elle réserve 3 000 kg pour le mercredi 9 décembre, alors la réservation est confirmée immédiatement et le jour compte 3 000 kg réservés de plus.
- [x] Étant donné que le jeudi 10 décembre a 18 000 kg réservés, quand Amel réserve 2 000 kg pour ce jour, alors la réservation est confirmée (total 20 000 kg).
- [x] Étant donné que le jeudi 10 décembre a 18 000 kg réservés, quand Amel réserve 2 001 kg pour ce jour, alors la réservation est refusée et un message indique que la capacité du jour est dépassée.
- [x] Étant donné que le vendredi 11 décembre a une capacité réduite à 12 000 kg avec 10 000 kg réservés, quand Amel réserve 2 500 kg pour ce jour, alors la réservation est refusée et un message indique que la capacité du jour est dépassée.
- [x] Étant donné que le mercredi 9 décembre est libre, quand Amel réserve 5 001 kg pour ce jour, alors la réservation est refusée et un message indique qu'une réservation fait entre 300 et 5 000 kg.
- [x] Étant donné que le mercredi 9 décembre est libre, quand Amel réserve 999 kg pour ce jour, alors la réservation est refusée et un message indique qu'en semaine une réservation fait au moins 1 000 kg (les petits lots sont acceptés le samedi).
- [x] Étant donné que nous sommes le lundi 7 décembre à 12h00, quand Amel réserve 2 000 kg pour le mardi 8 décembre, alors la réservation est refusée et un message indique que les réservations ferment la veille à 12h00.
- [x] Étant donné que nous sommes le lundi 7 décembre, quand Amel réserve 2 000 kg pour le mardi 15 décembre, alors la réservation est refusée et un message indique qu'on réserve au plus 7 jours à l'avance.
- [x] Étant donné que Brahim a déjà 2 réservations du lundi 7 au dimanche 13 décembre, quand il réserve 1 500 kg pour le jeudi 10 décembre, alors la réservation est refusée et un message indique que le maximum est de 2 livraisons par semaine.
- [x] Étant donné que Chérif a une pénalité jusqu'au 22 décembre, quand il réserve 1 500 kg pour le vendredi 11 décembre, alors la réservation est refusée et un message indique que sa pénalité limite ses réservations à 1 000 kg jusqu'au 22 décembre.

## Questions ouvertes

- Ligne 27 : une réservation annulée compte-t-elle dans les 2 livraisons par semaine ? R5 ne le dit pas. Hypothèse en attendant la réponse du client : non (Dalila a 1 réservation active, elle peut réserver le jeudi 10 déc). Sinon, « annuler et réserver à nouveau » serait impossible.
- Ligne 28 : un agriculteur peut-il avoir 2 réservations le même jour ? Aucune réponse ne l'interdit. Hypothèse : oui, tant que les autres règles sont respectées (la 2e compte dans les 2 par semaine).
