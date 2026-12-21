"""Les données de départ de chaque test. pytest les recrée avant chaque test.

La situation est celle des exemples de US-02 (docs/stories/US-02-reserver-un-jour-de-livraison.md) :
nous sommes le lundi 7 décembre 2026 à 10h00, la capacité normale est de 20 000 kg par jour."""
import datetime

import pytest
from fastapi.testclient import TestClient

from app.depot import Depot
from app.main import creer_app
from app.modeles import Agriculteur, Penalite, Reservation
from app.service import ServiceReservation

MAINTENANT = datetime.datetime(2026, 12, 7, 10, 0)

# Les agriculteurs de la story : nom → identifiant.
AMEL, BRAHIM, CHERIF, DALILA, RAMZI = "AGR-001", "AGR-002", "AGR-003", "AGR-004", "AGR-005"
KARIM = "AGR-006"            # adhérent (RM-11), pas dans les exemples de US-02
SALIM = "COM-001"            # commerçant grossiste : n'existe pas dans le registre (RM-01)


def reserver_directement(depot, agriculteur, jour, quantite, statut="confirmée"):
    """Ajoute une réservation de départ, sans passer par le Service (la situation « étant donné »)."""
    depot.enregistrer(Reservation(agriculteur=agriculteur, date=datetime.date.fromisoformat(jour),
                                  quantite=quantite, statut=statut))


@pytest.fixture
def depot():
    depot = Depot()
    for id, nom, adherent in [(AMEL, "Amel", False), (BRAHIM, "Brahim", False),
                              (CHERIF, "Chérif", False), (DALILA, "Dalila", False),
                              (RAMZI, "Ramzi", False), (KARIM, "Karim", True),
                              ("AGR-101", "Autre 1", False), ("AGR-102", "Autre 2", False),
                              ("AGR-103", "Autre 3", False), ("AGR-104", "Autre 4", False)]:
        depot.ajouter_agriculteur(Agriculteur(id=id, nom=nom, adherent=adherent))

    # Jeudi 10 déc : 18 000 kg déjà réservés par d'autres agriculteurs.
    for autre, quantite in [("AGR-101", 5000), ("AGR-102", 5000), ("AGR-103", 5000), ("AGR-104", 3000)]:
        reserver_directement(depot, autre, "2026-12-10", quantite)
    # Vendredi 11 déc : capacité réduite à 12 000 kg (panne), 10 000 kg déjà réservés.
    depot.fixer_capacite(datetime.date(2026, 12, 11), 12_000)
    for autre in ("AGR-101", "AGR-102"):
        reserver_directement(depot, autre, "2026-12-11", 5000)
    # Brahim : 2 réservations cette semaine (lundi 7 et mardi 8 déc, 1 000 kg chacune).
    reserver_directement(depot, BRAHIM, "2026-12-07", 1000)
    reserver_directement(depot, BRAHIM, "2026-12-08", 1000)
    # Chérif : livraison incomplète le lundi 23 nov, donc pénalité jusqu'au mardi 22 déc.
    depot.ajouter_penalite(Penalite(agriculteur=CHERIF, debut=datetime.date(2026, 11, 23),
                                    fin=datetime.date(2026, 12, 22)))
    # Dalila : a réservé lundi 7 et mercredi 9 déc, puis a annulé celle du mercredi 9.
    reserver_directement(depot, DALILA, "2026-12-07", 1000)
    reserver_directement(depot, DALILA, "2026-12-09", 1000, statut="annulée")
    # Ramzi : une réservation le mercredi 9 déc (2 000 kg).
    reserver_directement(depot, RAMZI, "2026-12-09", 2000)
    # Amel : aucune réservation, aucune pénalité. Salim n'est pas dans le registre.
    return depot


@pytest.fixture
def fabrique_service(depot):
    """Le Service seul, sans HTTP, à l'heure demandée (par défaut le lundi 7 décembre à 10h00)."""
    return lambda maintenant=MAINTENANT: ServiceReservation(depot, horloge=lambda: maintenant)


@pytest.fixture
def fabrique_client(depot):
    """Un client qui envoie de vraies requêtes HTTP à l'API, à l'heure demandée."""
    return lambda maintenant=MAINTENANT: TestClient(creer_app(depot, horloge=lambda: maintenant))


@pytest.fixture
def service(fabrique_service):
    return fabrique_service()


@pytest.fixture
def client(fabrique_client):
    return fabrique_client()
