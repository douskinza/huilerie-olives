"""US-02 — Réserver un jour de livraison : un test par exemple de la story
(docs/stories/US-02-reserver-un-jour-de-livraison.md, tableau des 28 exemples).

Chaque ligne est jouée deux fois :
- test_regle : le Service seul, sans HTTP. La décision est-elle la bonne, pour la bonne règle ?
- test_contrat : l'API. Même demande, même code HTTP que dans la story ?
La situation de départ est dans conftest.py : chaque test repart de zéro."""
import datetime

import pytest

from app.modeles import DemandeReservation
from app.service import Conflit, RegleNonRespectee
from conftest import AMEL, BRAHIM, CHERIF, DALILA, RAMZI, SALIM

# Heures de la colonne « Demande » (par défaut : le lundi 7 décembre 2026 à 10h00, voir conftest.py).
LUN_7_1159 = datetime.datetime(2026, 12, 7, 11, 59)
LUN_7_1200 = datetime.datetime(2026, 12, 7, 12, 0)
MAR_22_DEC = datetime.datetime(2026, 12, 22, 10, 0)
MER_23_DEC = datetime.datetime(2026, 12, 23, 10, 0)
LUN_25_JANV = datetime.datetime(2027, 1, 25, 10, 0)
PAR_DEFAUT = None

EXEMPLES = [
    # n°  qui     date          kg     « maintenant »   attendu     code HTTP
    (1,  AMEL,   "2026-12-09", 3000, PAR_DEFAUT,  "acceptée", 201),  # cas normal (mercredi)
    (2,  SALIM,  "2026-12-09", 3000, PAR_DEFAUT,  "RM-01",    400),  # non inscrit
    (3,  AMEL,   "2026-12-10", 2000, PAR_DEFAUT,  "acceptée", 201),  # RM-04 : 20 000 kg pile
    (4,  AMEL,   "2026-12-10", 2001, PAR_DEFAUT,  "RM-04",    409),  # RM-04 : 20 001 kg
    (5,  AMEL,   "2026-12-11", 2000, PAR_DEFAUT,  "acceptée", 201),  # RM-13 : 12 000 kg pile
    (6,  AMEL,   "2026-12-11", 2500, PAR_DEFAUT,  "RM-13",    409),  # RM-13 : dépasse la capacité réduite
    (7,  AMEL,   "2026-12-12",  300, PAR_DEFAUT,  "acceptée", 201),  # RM-05 et RM-06 : minimum, samedi
    (8,  AMEL,   "2026-12-12",  299, PAR_DEFAUT,  "RM-05",    400),  # moins de 300 kg
    (9,  AMEL,   "2026-12-09", 5000, PAR_DEFAUT,  "acceptée", 201),  # RM-05 : maximum
    (10, AMEL,   "2026-12-09", 5001, PAR_DEFAUT,  "RM-05",    400),  # plus de 5 000 kg
    (11, AMEL,   "2026-12-09", 1000, PAR_DEFAUT,  "acceptée", 201),  # RM-06 : minimum en semaine
    (12, AMEL,   "2026-12-09",  999, PAR_DEFAUT,  "RM-06",    400),  # moins de 1 000 kg en semaine
    (13, AMEL,   "2026-12-12",  999, PAR_DEFAUT,  "acceptée", 201),  # RM-06 : petits lots le samedi
    (14, AMEL,   "2026-12-13", 2000, PAR_DEFAUT,  "RM-03",    400),  # dimanche
    (15, AMEL,   "2026-12-08", 2000, LUN_7_1159,  "acceptée", 201),  # RM-07 : avant 12h00
    (16, AMEL,   "2026-12-08", 2000, LUN_7_1200,  "RM-07",    400),  # RM-07 : 12h00 précises = fermé
    (17, AMEL,   "2026-12-14", 2000, PAR_DEFAUT,  "acceptée", 201),  # RM-10 : 7 jours à l'avance
    (18, AMEL,   "2026-12-15", 2000, PAR_DEFAUT,  "RM-10",    409),  # RM-10 : 8 jours à l'avance
    (19, BRAHIM, "2026-12-10", 1500, PAR_DEFAUT,  "RM-09",    409),  # 3e réservation de la semaine
    (20, BRAHIM, "2026-12-14", 1500, PAR_DEFAUT,  "acceptée", 201),  # RM-09 : nouvelle semaine
    (21, CHERIF, "2026-12-11", 1500, PAR_DEFAUT,  "RM-12",    409),  # pénalité, plus de 1 000 kg
    (22, CHERIF, "2026-12-11", 1000, PAR_DEFAUT,  "acceptée", 201),  # 1 000 kg n'est pas « plus de »
    (23, CHERIF, "2026-12-23", 3000, MAR_22_DEC,  "RM-12",    409),  # dernier jour de pénalité
    (24, CHERIF, "2026-12-24", 3000, MER_23_DEC,  "acceptée", 201),  # pénalité terminée
    (25, AMEL,   "2027-01-30",  500, LUN_25_JANV, "acceptée", 201),  # RM-03 : dernier jour de la saison
    (26, AMEL,   "2027-02-01", 2000, LUN_25_JANV, "RM-03",    400),  # hors saison
    (27, DALILA, "2026-12-10", 1500, PAR_DEFAUT,  "acceptée", 201),  # hypothèse : l'annulée ne compte pas
    (28, RAMZI,  "2026-12-09", 1000, PAR_DEFAUT,  "acceptée", 201),  # hypothèse : 2 réservations le même jour
]

par_exemple = pytest.mark.parametrize(
    "n, qui, date, quantite, maintenant, attendu, code", EXEMPLES,
    ids=[f"exemple {e[0]}" for e in EXEMPLES])


def decision(service, qui, date, quantite):
    """« acceptée », ou le message de refus (qui cite la règle)."""
    demande = DemandeReservation(agriculteur=qui, date=date, quantite=quantite)
    try:
        service.reserver(demande)
        return "acceptée"
    except (RegleNonRespectee, Conflit) as refus:
        return str(refus)


def test_les_28_exemples_de_la_story_sont_la():
    assert [e[0] for e in EXEMPLES] == list(range(1, 29))


@par_exemple
def test_regle(fabrique_service, n, qui, date, quantite, maintenant, attendu, code):
    """Le Service, sans HTTP : la bonne décision, pour la bonne règle."""
    service = fabrique_service(maintenant) if maintenant else fabrique_service()
    resultat = decision(service, qui, datetime.date.fromisoformat(date), quantite)
    if attendu == "acceptée":
        assert resultat == "acceptée"
    else:
        assert attendu in resultat


@par_exemple
def test_contrat(fabrique_client, n, qui, date, quantite, maintenant, attendu, code):
    """L'API : même demande, même code HTTP que dans la story."""
    client = fabrique_client(maintenant) if maintenant else fabrique_client()
    reponse = client.post("/reservations", json={"agriculteur": qui, "date": date, "quantite": quantite})
    assert reponse.status_code == code
    if code == 201:
        assert reponse.json()["statut"] == "confirmée"
    else:
        assert attendu in reponse.json()["message"]
