# US-01 — Voir les jours disponibles

En tant qu'agriculteur, je veux voir les jours où le moulin peut encore recevoir mes olives
afin de choisir rapidement un jour de livraison.

**Exigences liées :** REQ-F-01

**Contrat d'API :** `GET /jours/disponibles` · **Séquence :** `docs/modeles/sequence-voir-jours-disponibles.drawio.png` (voir `docs/api/openapi.yaml`)

**Test :** `tests/test_us01.py`

## Critères d'acceptation

- [x] Étant donné que le jeudi 10 décembre a déjà 20 000 kg réservés, quand je consulte les jours disponibles le lundi 7 décembre, alors le jeudi 10 décembre n'apparaît pas dans la liste.

## Questions ouvertes

- Qu'appelle-t-on un jour « disponible » : un jour où il reste de la capacité, ou un jour que je peux encore réserver (fenêtre de 7 jours, veille avant 12h00) ? Hypothèse : on affiche les jours réservables avec la capacité restante.
