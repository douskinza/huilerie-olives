"""Couche API : reçoit les requêtes HTTP et renvoie les réponses (ADR-001).
Aucune règle métier ici : elles sont toutes dans le Service."""
import datetime

from fastapi import FastAPI, Query
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse

from app.depot import Depot
from app.modeles import (Agriculteur, DemandeReservation, Erreur, JourDisponible, Penalite,
                         Reservation)
from app.service import Conflit, RegleNonRespectee, ServiceReservation


def reponse_refus(description):
    """Une réponse d'erreur du contrat : un objet Erreur, avec sa description."""
    return {"model": Erreur, "description": description}


def creer_app(depot, horloge=datetime.datetime.now):
    service = ServiceReservation(depot, horloge)
    app = FastAPI(title="Planification des livraisons d'olives", version="1.0.0")

    @app.exception_handler(RequestValidationError)
    def demande_mal_ecrite(requete, erreur):
        return JSONResponse(status_code=400, content={
            "message": "Demande mal écrite : vérifiez l'agriculteur, la date (AAAA-MM-JJ) "
                       "et la quantité (un nombre entier de kg)."})

    @app.get("/jours/disponibles", summary="Voir les jours disponibles (US-01)",
             response_model=list[JourDisponible],
             response_description="Jours réservables par cet agriculteur, avec la capacité restante",
             responses={400: reponse_refus("Agriculteur manquant ou non inscrit à l'huilerie")})
    def voir_jours_disponibles(agriculteur: str = Query()):
        try:
            return service.chercher_jours_disponibles(agriculteur)
        except RegleNonRespectee as refus:
            return JSONResponse(status_code=400, content={"message": str(refus)})

    @app.post("/reservations", summary="Réserver un jour de livraison (US-02)", status_code=201,
              response_model=Reservation, response_description="Réservation créée et confirmée immédiatement",
              responses={400: reponse_refus("Demande refusée par une règle (jour, saison, quantité, "
                                            "délai de la veille, agriculteur non inscrit)"),
                         409: reponse_refus("Conflit avec l'état actuel (trop à l'avance, pénalité, "
                                            "2 livraisons déjà réservées, capacité du jour dépassée)")})
    def reserver(demande: DemandeReservation):
        try:
            return service.reserver(demande)
        except RegleNonRespectee as refus:
            return JSONResponse(status_code=400, content={"message": str(refus)})
        except Conflit as refus:
            return JSONResponse(status_code=409, content={"message": str(refus)})

    app.openapi = lambda: contrat(app)
    return app


def contrat(app):
    """Le contrat affiché sur /docs. FastAPI y ajoute une réponse 422 que notre
    contrat n'a pas (une demande mal écrite reçoit 400) : on la retire."""
    if app.openapi_schema is None:
        schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
        for operations in schema["paths"].values():
            for operation in operations.values():
                operation["responses"].pop("422", None)
        for nom in ("HTTPValidationError", "ValidationError"):
            schema["components"]["schemas"].pop(nom, None)
        app.openapi_schema = schema
    return app.openapi_schema


def depot_de_demonstration():
    """Quelques agriculteurs et réservations pour essayer l'application à la main.
    La situation revient à chaque redémarrage."""
    depot = Depot()
    depot.ajouter_agriculteur(Agriculteur(id="AGR-001", nom="Amel"))
    depot.ajouter_agriculteur(Agriculteur(id="AGR-002", nom="Brahim"))
    depot.ajouter_agriculteur(Agriculteur(id="AGR-006", nom="Karim", adherent=True))
    depot.ajouter_penalite(Penalite(agriculteur="AGR-002", debut=datetime.date(2026, 11, 23),
                                    fin=datetime.date(2026, 12, 22)))
    depot.enregistrer(Reservation(agriculteur="AGR-001", date=datetime.date(2026, 12, 10), quantite=3000))
    return depot


# L'application lancée par : uvicorn app.main:app --reload
app = creer_app(depot_de_demonstration())
