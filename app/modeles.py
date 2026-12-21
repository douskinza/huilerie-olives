"""Les classes du modèle du domaine (docs/modeles/domaine.drawio.png).
Elles servent aussi de schémas au contrat d'API (docs/api/openapi.yaml)."""
import datetime
from typing import Literal

from pydantic import BaseModel, Field

CAPACITE_NORMALE = 20_000  # kg par jour (RM-04)


class Agriculteur(BaseModel):
    id: str
    nom: str
    adherent: bool = False  # contrat pour la saison (RM-11)


class Jour(BaseModel):
    date: datetime.date
    capacite: int = CAPACITE_NORMALE


class Reservation(BaseModel):
    id: int | None = None
    agriculteur: str
    date: datetime.date
    quantite: int
    statut: Literal["confirmée", "annulée"] = "confirmée"


class Penalite(BaseModel):
    agriculteur: str
    debut: datetime.date
    fin: datetime.date  # dernier jour de la pénalité, inclus (RM-12)
    annulee: bool = False
    motif_annulation: str | None = None


class DemandeReservation(BaseModel):
    """Ce que l'agriculteur envoie avec POST /reservations."""
    agriculteur: str
    date: datetime.date
    quantite: int

    model_config = {"json_schema_extra": {"examples": [
        {"agriculteur": "AGR-014", "date": "2026-12-09", "quantite": 3000}]}}


class JourDisponible(BaseModel):
    date: datetime.date
    capaciteRestante: int  # kg : capacité du jour moins les quantités déjà réservées


class Erreur(BaseModel):
    message: str
