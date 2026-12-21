# Huilerie — Planification des livraisons d'olives

**Équipe :** LIBIS 2 · G9 — Aicha Kribi-Wajd Maatoug-Kenza Dous
**Client :** le gérant de l'huilerie
**Saison :** du lundi 16 novembre 2026 au samedi 30 janvier 2027

## 1. Vision

- **Problème métier.** Sans planification, les livraisons d'olives des agriculteurs risquent de dépasser la capacité du moulin (20 000 kg par jour), et les livraisons très incomplètes ne sont pas sanctionnées.
- **Parties prenantes.**
  - Agriculteurs inscrits, dont les adhérents (contrat pour la saison) : réserver un jour de livraison.
  - Agent de pesée : réserver pour un agriculteur au téléphone, enregistrer les pesées et les absences.
  - Maître moulinier : changer la capacité d'un jour (panne, entretien).
  - Gérant : annuler une pénalité, suivre la saison.
  - Non concernés : les commerçants grossistes (R1).
- **Objectifs** *(les valeurs non données par le client restent à valider)*
  - OBJ-01 — Réduire le nombre de jours où les quantités livrées dépassent la capacité du moulin de [valeur actuelle à mesurer] à [valeur cible à valider] d'ici [délai à valider].
  - OBJ-02 — Réduire le nombre de livraisons manquées ou de moins de la moitié de la quantité réservée de [valeur actuelle à mesurer] à [valeur cible à valider] d'ici [délai à valider].
- **L'essentiel (R9).** Réserver un jour sans dépasser la capacité du moulin, dans les règles du client, et sanctionner les livraisons très incomplètes.

## 2. Périmètre

- **Dans la version 1 :** réserver, annuler et consulter ses réservations ; réserver pour un agriculteur au téléphone ; enregistrer pesées et absences ; changer la capacité d'un jour ; pénalité automatique et son annulation ; suivi de la saison par jour et par semaine.
- **Hors périmètre :** commerçants grossistes (R1), paiement en ligne (R7), modification de la quantité d'une réservation (R3 : on annule et on réserve à nouveau).
- **Question ouverte :** SMS de rappel la veille de la livraison (R8, pas décidé). Les autres questions ouvertes et leurs hypothèses sont dans `docs/exigences.md`.

## 3. Exigences

- Version 2 : [`docs/exigences.md`](docs/exigences.md) — 10 exigences fonctionnelles (REQ-F), 2 non fonctionnelles (REQ-NF), 18 règles métier (RM-01 à RM-18), chacune avec sa source (R1 à R14).

## 4. Backlog et User Stories

- Backlog priorisé : [`docs/backlog.md`](docs/backlog.md) — 14 stories : 5 Must, 6 Should, 2 Could, 1 Won't. Seule US-02 est prête.
- Une story par fichier : [`docs/stories/`](docs/stories/). La story principale est US-02 « Réserver un jour de livraison » (28 exemples, 10 critères d'acceptation, codes HTTP).

## 5. Modèles (TP3)

| Diagramme | Question à laquelle il répond | Fichier |
|-----------|-------------------------------|---------|
| Cas d'utilisation | Qui utilise le système, pour faire quoi ? | `docs/modeles/cas-utilisation.drawio.png` |
| Modèle du domaine | Que doit-il retenir ? | `docs/modeles/domaine.drawio.png` |
| Séquence US-02 | Qui vérifie quoi, dans quel ordre ? | `docs/modeles/sequence-reserver.drawio.png` |
| Séquence US-01 | idem, pour consulter | `docs/modeles/sequence-voir-jours-disponibles.drawio.png` |
| Séquence US-07 | idem, pour enregistrer une pesée | `docs/modeles/sequence-enregistrer-pesee.drawio.png` |

![Cas d'utilisation](docs/modeles/cas-utilisation.drawio.png)

![Modèle du domaine](docs/modeles/domaine.drawio.png)

Les fichiers `.drawio.png` contiennent une copie du diagramme : ils se rouvrent et se modifient dans draw.io (Fichier → Ouvrir). Pour enregistrer : Fichier → Exporter en → PNG, en cochant « Inclure une copie de mon diagramme ».

## 6. Contrat d'API

- [`docs/api/openapi.yaml`](docs/api/openapi.yaml), à ouvrir dans [Swagger Editor](https://editor.swagger.io) :
  - `GET /jours/disponibles` (US-01) : 200 / 400
  - `POST /reservations` (US-02) : 201 / 400 / 409
  - `POST /reservations/{id}/pesee` (US-07) : 201 / 400 / 404 / 409
- 400 : la demande enfreint une règle et sera toujours refusée. 409 : la demande est correcte, mais l'état actuel l'empêche.

## 7. Architecture

[`docs/adr/ADR-001-architecture-en-couches.md`](docs/adr/ADR-001-architecture-en-couches.md) : monolithe en couches **API → Service → Dépôt → Base de données**. Chaque couche n'appelle que celle juste en dessous ; les règles métier sont dans le Service.

## 8. Structure du dossier

```
huilerie-livraisons/
├── README.md
├── docs/                                        ← documentation du projet
│   ├── exigences.md                             ← exigences v2, règles métier, hors périmètre, questions ouvertes
│   ├── backlog.md                               ← 14 stories priorisées
│   ├── stories/                                 ← une User Story par fichier
│   │   ├── US-01-voir-jours-disponibles.md
│   │   ├── US-02-reserver-un-jour-de-livraison.md   ← story principale
│   │   └── US-03-… à US-14-…
│   ├── adr/
│   │   └── ADR-001-architecture-en-couches.md
│   ├── modeles/
│   │   ├── cas-utilisation.drawio.png
│   │   ├── domaine.drawio.png
│   │   ├── sequence-voir-jours-disponibles.drawio.png   ← US-01 (GET)
│   │   ├── sequence-reserver.drawio.png                 ← US-02 (POST)
│   │   └── sequence-enregistrer-pesee.drawio.png        ← US-07 (POST)
│   └── api/
│       └── openapi.yaml                         ← contrat d'API de US-01, US-02, US-07
├── app/                                         ← le code, en couches (ADR-001)
│   ├── main.py                                  ← API : GET /jours/disponibles, POST /reservations
│   ├── service.py                               ← Service : les règles métier (ordre du diagramme de séquence)
│   ├── depot.py                                 ← Dépôt : lit et enregistre dans la base (SQLite)
│   └── modeles.py                               ← les classes du modèle du domaine
├── tests/                                       ← les tests automatisés (pytest)
│   ├── conftest.py                              ← la situation de départ des exemples de US-02
│   ├── test_us01.py                             ← US-01 : son critère d'acceptation
│   ├── test_us02_exemples.py                    ← US-02 : un test par exemple (28)
│   └── test_us02_criteres.py                    ← US-02 : un test par critère d'acceptation (10)
├── .github/
│   ├── workflows/tests.yml                      ← l'intégration continue : les tests à chaque envoi
│   └── pull_request_template.md                 ← le modèle de pull request (Definition of Done)
└── tp/                                          ← réponses aux questions des TP
    ├── TP1-reponses.md
    └── TP2-reponses.md
```

- `docs/` contient le projet ; `tp/` contient les réponses aux TP (pour le projet, seuls les livrables de `docs/` sont demandés au TP2 et au TP3).

## 9. Traçabilité

```
EXIGENCE / RÈGLE MÉTIER   docs/exigences.md — REQ-F-05, RM-04
        ↓
USER STORY                docs/stories/US-02-reserver-un-jour-de-livraison.md
        ↓
CRITÈRE D'ACCEPTATION     Étant donné… quand… alors…
        ↓
MODÈLE DU DOMAINE         Réservation, Jour et leurs règles
        ↓
CONTRAT D'API             POST /reservations → 201 / 400 / 409
        ↓
SÉQUENCE                  le Service vérifie, le Dépôt enregistre
        ↓
TEST AUTOMATISÉ           tests/ — un test par exemple, au TP4
```

## 10. Lancer le code et les tests

```
pip install -r requirements.txt
pytest                              # lance les 68 tests
uvicorn app.main:app --reload       # essayer l'API : ouvrir le port 8000, ajouter /docs à l'adresse
```

À chaque `git push`, GitHub lance `pytest` (`.github/workflows/tests.yml`) : coche verte ou croix rouge dans l'onglet **Actions** et sur la pull request.

Le Service reçoit une horloge (`ServiceReservation(depot, horloge)`) : les règles « veille avant 12h00 », « 7 jours à l'avance » et « pénalité de 30 jours » dépendent de l'heure, et les tests fixent « maintenant » (lundi 7 décembre 2026, 10h00 par défaut).

## 11. Avancement

| TP | Contenu | État |
|----|---------|------|
| TP1 | Cadrage, premières exigences | fait ([`tp/TP1-reponses.md`](tp/TP1-reponses.md)) |
| TP2 | Exigences v2, User Stories, backlog | fait |
| TP3 | Modèles, contrat d'API, séquences | fait |
| TP4 | Code et tests de la story principale US-02 | fait : 68 tests, GitHub Actions |

| Story | État |
|-------|------|
| US-01 Voir les jours disponibles | Codée et testée (1 critère) |
| US-02 Réserver un jour de livraison | Codée et testée : 28 exemples, 10 critères d'acceptation |
| US-03 à US-14 | Pas codées (critères à écrire au raffinement) |
