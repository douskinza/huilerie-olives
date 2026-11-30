# Exigences — Huilerie : planification des livraisons d'olives (version 2)

## Exigences fonctionnelles

- **REQ-F-01** — Le système doit permettre à un agriculteur de consulter les jours disponibles pour livrer ses olives. *(inchangée)*
- **REQ-F-02** — Le système doit permettre à un agriculteur d'effectuer une réservation d'un jour de livraison, avec la quantité prévue en kilogrammes, confirmée immédiatement. *(modifiée — R2)*
- **REQ-F-03** — Le système doit permettre au maître moulinier de modifier la capacité d'un jour. *(modifiée — R6, remplace « gérer la capacité »)*
- **REQ-F-04** — Le système doit permettre à l'agent de pesée d'enregistrer la quantité pesée de chaque réservation, ou l'absence de l'agriculteur. *(modifiée — R6, remplace « enregistrer ce qui arrive »)*
- **REQ-F-05** — Le système doit refuser une réservation qui ferait dépasser la capacité du jour. *(modifiée — R4)*
- **REQ-F-06** — Le système doit limiter à 1 000 kg les réservations d'un agriculteur pendant 30 jours après une livraison de moins de la moitié de la quantité réservée, ou une absence. *(modifiée — R11, remplace « sanctionner les livraisons incomplètes »)*
- **REQ-F-07** — Le système doit permettre à un agriculteur d'annuler ses propres réservations. *(nouvelle — R3)*
- **REQ-F-08** — Le système doit permettre à l'agent de pesée de réserver pour un agriculteur qui téléphone, jusqu'au jour même. *(nouvelle — R12)*
- **REQ-F-09** — Le système doit permettre au gérant d'annuler une pénalité, avec un motif. *(nouvelle — R12)*
- **REQ-F-10** — Le système doit permettre au gérant de suivre la saison : par jour (quantité réservée, quantité livrée, taux de remplissage) et par semaine (nombre de livraisons manquées ou de moins de la moitié). *(modifiée — R13, remplace « suivre la saison »)*

## Exigences non fonctionnelles

- **REQ-NF-01** — Le système doit être simple à utiliser. *(inchangée)*
- **REQ-NF-02** — Le système doit être accessible depuis un ordinateur et un téléphone. *(inchangée)*

## Règles métier

- **RM-01** — Seuls les agriculteurs inscrits à l'huilerie réservent. *(nouvelle — R1)*
- **RM-02** — Une réservation porte sur un jour entier et indique une quantité en kg. *(nouvelle — R2)*
- **RM-03** — Le jour de livraison est du lundi au samedi, du lundi 16 novembre 2026 au samedi 30 janvier 2027 (bornes incluses). *(nouvelle — R4)*
- **RM-04** — Le moulin traite au plus 20 000 kg par jour : une réservation est acceptée si la somme des quantités réservées ce jour-là, la sienne comprise, est inférieure ou égale à la capacité du jour (20 000 kg pile est accepté). *(nouvelle — R4)*
- **RM-05** — Une réservation porte sur 300 à 5 000 kg (bornes incluses). *(nouvelle — R5)*
- **RM-06** — Du lundi au vendredi, une réservation fait au moins 1 000 kg ; de 300 à 999 kg, elle n'est acceptée que le samedi. *(nouvelle — R14)*
- **RM-07** — Une réservation se fait au plus tard la veille avant 12h00 ; à 12h00 précises, c'est fermé. *(nouvelle — R2)*
- **RM-08** — Une réservation peut être annulée jusqu'à la veille, avant 12h00. *(nouvelle — R3)*
- **RM-09** — Un agriculteur a au plus 2 livraisons réservées par semaine (du lundi au dimanche) ; elles comptent toutes les réservations de la semaine, déjà livrées ou non. *(nouvelle — R5)*
- **RM-10** — Un agriculteur réserve au plus 7 jours à l'avance (le lundi 7 décembre, jusqu'au lundi 14 décembre). *(nouvelle — R5)*
- **RM-11** — Un adhérent (contrat pour la saison) réserve au plus 14 jours à l'avance (le lundi 7 décembre, jusqu'au lundi 21 décembre) ; les autres règles sont les mêmes. *(nouvelle — R10)*
- **RM-12** — Un agriculteur qui livre moins de la moitié de sa quantité réservée, ou ne vient pas, ne peut plus, pendant 30 jours, réserver plus de 1 000 kg, quel que soit le jour de livraison (livraison incomplète le lundi 23 novembre : réservations jusqu'à 5 000 kg de nouveau possibles à partir du mercredi 23 décembre). *(nouvelle — R11)*
- **RM-13** — Quand la capacité d'un jour change, les réservations déjà faites restent valables ; aucune nouvelle réservation ne dépasse la nouvelle capacité. *(nouvelle — R6)*
- **RM-14** — L'agent de pesée peut réserver pour un agriculteur après la veille à 12h00 et jusqu'au jour même ; toutes les autres règles s'appliquent aussi à lui. *(nouvelle — R12)*
- **RM-15** — Seul le maître moulinier change la capacité d'un jour. *(nouvelle — R12)*
- **RM-16** — Seul le gérant peut annuler une pénalité, et il doit donner un motif. *(nouvelle — R12)*
- **RM-17** — Seul le gérant voit les chiffres de suivi de la saison. *(nouvelle — R13)*
- **RM-18** — Le taux de remplissage d'un jour est la quantité livrée (somme des pesées) divisée par la capacité du jour. *(nouvelle — R13)*

## Hors périmètre v1

- Réservation par les commerçants grossistes (ils nous vendent des olives) — R1
- Paiement en ligne de la trituration — R7 (gardé au backlog en Won't, voir US-14)
- Modification de la quantité d'une réservation (on annule et on réserve à nouveau) — R3

## Questions ouvertes

- Envoi d'un SMS de rappel la veille de la livraison — R8 : le client n'a pas encore décidé.
- Une réservation annulée compte-t-elle dans les 2 livraisons par semaine (RM-09) ? R5 parle des « réservations de la semaine, déjà livrées ou non », sans citer les annulées. *Hypothèse : non (sinon « annuler et réserver à nouveau » serait impossible).*
- Un agriculteur peut-il avoir 2 réservations le même jour ? Aucune réponse ne l'interdit. *Hypothèse : oui, tant que les autres règles sont respectées.*
- Annulation à 12h00 précises (RM-08) : *hypothèse : fermé, comme pour la réservation.*
- Jusqu'à quelle heure le jour même l'agent de pesée peut-il réserver (RM-14) ? *Hypothèse : jusqu'à la fin de la journée de travail du moulin.*
- Livraison d'exactement la moitié de la quantité réservée : pénalité ? R11 dit « moins de la moitié ». *Hypothèse : pas de pénalité.*
- Livraison supérieure à la quantité réservée : acceptée ou non ? Rien n'est dit. *Hypothèse : acceptée, sans pénalité.*
- Nouvelle livraison incomplète pendant une pénalité : les 30 jours repartent-ils ? *Hypothèse : oui, à partir de la nouvelle date.*
- Réservations > 1 000 kg déjà faites avant la pénalité : *hypothèse : elles restent valables.*
- Peut-on corriger une pesée déjà enregistrée ? Rien n'est dit. *Hypothèse : non en v1.*
- La capacité d'un jour peut-elle dépasser 20 000 kg, ou être mise à 0 (panne totale) ? *Hypothèse : jamais au-dessus de 20 000 ; 0 permis.*
- La liste des agriculteurs (adhérents compris) est importée du registre de l'huilerie — R9 : pas d'écran d'ajout d'agriculteur. *Hypothèse : l'import est fait hors application.*
- « La veille avant 12h00 » (RM-07, RM-08) pour une livraison le lundi : la veille est-elle le dimanche (12h00) ou le samedi, puisque le moulin ne travaille pas le dimanche ? R2 et R3 ne le disent pas. *Hypothèse : la veille est calendaire, donc le dimanche à 12h00.*
- Un agriculteur peut-il consulter ses propres réservations ? Aucune réponse du client ne le demande ; seule l'annulation (R3) le suppose. Aucune exigence ne couvre US-04. *Hypothèse : oui, en lecture seule ; à confirmer avant de la développer.*
