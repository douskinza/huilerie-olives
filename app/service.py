"""Couche Service : applique les règles métier (ADR-001).
Aucune règle n'est dans l'API ni dans le Dépôt. Le Service reçoit l'heure de l'horloge
au lieu de la lire lui-même : les tests peuvent ainsi fixer « maintenant »."""
import datetime

from app.modeles import CAPACITE_NORMALE, JourDisponible, Reservation

DEBUT_SAISON = datetime.date(2026, 11, 16)   # lundi (RM-03)
FIN_SAISON = datetime.date(2027, 1, 30)      # samedi (RM-03)
QUANTITE_MIN, QUANTITE_MAX = 300, 5_000      # RM-05
MINIMUM_EN_SEMAINE = 1_000                   # RM-06
PLAFOND_PENALITE = 1_000                     # RM-12
LIVRAISONS_PAR_SEMAINE = 2                   # RM-09
AVANCE_MAX = 7                               # RM-10
AVANCE_MAX_ADHERENT = 14                     # RM-11
HEURE_LIMITE = datetime.time(12, 0)          # RM-07

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]


class RegleNonRespectee(Exception):
    """La demande elle-même est fausse : code 400."""


class Conflit(Exception):
    """La demande est correcte, mais l'état actuel l'empêche : code 409."""


def kg(quantite):
    """20000 devient « 20 000 kg »."""
    return f"{quantite:,} kg".replace(",", " ")


def date_en_lettres(date):
    """2026-12-22 devient « 22 décembre »."""
    return f"{date.day} {MOIS[date.month - 1]}"


def en_saison(date):
    """Du lundi au samedi, du 16 novembre 2026 au 30 janvier 2027, bornes incluses (RM-03)."""
    return DEBUT_SAISON <= date <= FIN_SAISON and date.weekday() != 6  # 6 = dimanche


def reservations_ouvertes(date, maintenant):
    """Une réservation se fait au plus tard la veille avant 12h00 ; à 12h00 précises, c'est fermé (RM-07)."""
    fermeture = datetime.datetime.combine(date - datetime.timedelta(days=1), HEURE_LIMITE)
    return maintenant < fermeture


class ServiceReservation:
    def __init__(self, depot, horloge=datetime.datetime.now):
        self.depot = depot
        self.horloge = horloge

    def chercher_jours_disponibles(self, id_agriculteur):
        """US-01 — plan : docs/modeles/sequence-voir-jours-disponibles.drawio.png"""
        agriculteur = self.depot.lire_agriculteur(id_agriculteur)
        if agriculteur is None:
            raise RegleNonRespectee(f"L'agriculteur {id_agriculteur} n'est pas inscrit à l'huilerie (RM-01).")
        maintenant = self.horloge()
        avance_max = AVANCE_MAX_ADHERENT if agriculteur.adherent else AVANCE_MAX
        disponibles = []
        for decalage in range(avance_max + 1):
            date = maintenant.date() + datetime.timedelta(days=decalage)
            if not en_saison(date) or not reservations_ouvertes(date, maintenant):
                continue
            restante = (self.depot.lire_jour(date).capacite
                        - sum(r.quantite for r in self.depot.lire_reservations_du_jour(date)))
            if restante > 0:
                disponibles.append(JourDisponible(date=date, capaciteRestante=restante))
        return disponibles

    def reserver(self, demande):
        """US-02 — plan : docs/modeles/sequence-reserver.drawio.png"""
        maintenant = self.horloge()
        aujourd_hui = maintenant.date()

        # 1. Jour, quantité, délai de la veille ? (400)
        if not en_saison(demande.date):
            raise RegleNonRespectee(
                "Une livraison se fait du lundi au samedi, du 16 novembre 2026 au 30 janvier 2027 (RM-03).")
        if not QUANTITE_MIN <= demande.quantite <= QUANTITE_MAX:
            raise RegleNonRespectee(
                f"Une réservation fait entre {QUANTITE_MIN} et {kg(QUANTITE_MAX)} (RM-05).")
        if demande.date.weekday() != 5 and demande.quantite < MINIMUM_EN_SEMAINE:  # 5 = samedi
            raise RegleNonRespectee(
                f"En semaine, une réservation fait au moins {kg(MINIMUM_EN_SEMAINE)} ; "
                "les petits lots sont acceptés le samedi (RM-06).")
        if not reservations_ouvertes(demande.date, maintenant):
            raise RegleNonRespectee("Les réservations ferment la veille à 12h00 (RM-07).")

        # 2. Lire l'agriculteur et ses pénalités. Inscrit ? (400)
        agriculteur = self.depot.lire_agriculteur(demande.agriculteur)
        if agriculteur is None:
            raise RegleNonRespectee(
                f"L'agriculteur {demande.agriculteur} n'est pas inscrit à l'huilerie (RM-01).")
        penalites = self.depot.lire_penalites(demande.agriculteur)

        # 3. Trop à l'avance ? 7 jours, 14 pour un adhérent (409)
        avance_max = AVANCE_MAX_ADHERENT if agriculteur.adherent else AVANCE_MAX
        if (demande.date - aujourd_hui).days > avance_max:
            regle = "RM-11" if agriculteur.adherent else "RM-10"
            raise Conflit(f"On réserve au plus {avance_max} jours à l'avance ({regle}).")

        # 4. Pénalité en cours et plus de 1 000 kg ? (409)
        for penalite in penalites:
            if (not penalite.annulee and penalite.debut <= aujourd_hui <= penalite.fin
                    and demande.quantite > PLAFOND_PENALITE):
                raise Conflit(
                    f"Sa pénalité limite ses réservations à {kg(PLAFOND_PENALITE)} "
                    f"jusqu'au {date_en_lettres(penalite.fin)} (RM-12).")

        # 5. Lire les réservations de la semaine (lundi–dimanche). Déjà 2 livraisons ? (409)
        lundi = demande.date - datetime.timedelta(days=demande.date.weekday())
        dimanche = lundi + datetime.timedelta(days=6)
        de_la_semaine = self.depot.lire_reservations_de_l_agriculteur(demande.agriculteur, lundi, dimanche)
        if len(de_la_semaine) >= LIVRAISONS_PAR_SEMAINE:
            raise Conflit(
                f"Le maximum est de {LIVRAISONS_PAR_SEMAINE} livraisons par semaine (RM-09).")

        # 6. Lire le jour et ses réservations. Total au-dessus de la capacité ? (409)
        jour = self.depot.lire_jour(demande.date)
        total = sum(r.quantite for r in self.depot.lire_reservations_du_jour(demande.date)) + demande.quantite
        if total > jour.capacite:
            regle = "RM-04" if jour.capacite == CAPACITE_NORMALE else "RM-13"
            raise Conflit(f"La capacité du jour est dépassée ({kg(total)} sur {kg(jour.capacite)}) ({regle}).")

        # 7. Enregistrer la réservation, confirmée tout de suite (RM-02).
        return self.depot.enregistrer(Reservation(
            agriculteur=demande.agriculteur, date=demande.date,
            quantite=demande.quantite, statut="confirmée"))
