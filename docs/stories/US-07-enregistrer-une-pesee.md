# US-07 — Enregistrer une pesée

En tant qu'agent de pesée, je veux enregistrer la quantité pesée d'une réservation
afin de connaître ce qui a réellement été livré.

**Exigences liées :** REQ-F-04

**Contrat d'API :** `POST /reservations/{id}/pesee` · **Séquence :** `docs/modeles/sequence-enregistrer-pesee.drawio.png` (voir `docs/api/openapi.yaml`)

## Critères d'acceptation

- *(à écrire au raffinement)*

## Questions ouvertes

- Peut-on corriger une pesée enregistrée ? Hypothèse : non en v1.
- Livraison supérieure à la quantité réservée : hypothèse, acceptée sans pénalité.
