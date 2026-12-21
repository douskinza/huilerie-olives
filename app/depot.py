"""Couche Dépôt : lit et enregistre les données dans la base (ADR-001)."""
import datetime
import sqlite3

from app.modeles import CAPACITE_NORMALE, Agriculteur, Jour, Penalite, Reservation


class Depot:
    def __init__(self, fichier=":memory:"):
        self.base = sqlite3.connect(fichier, check_same_thread=False)
        self.base.row_factory = sqlite3.Row
        self.base.executescript("""
            CREATE TABLE IF NOT EXISTS agriculteur (
                id TEXT PRIMARY KEY, nom TEXT, adherent INTEGER);
            CREATE TABLE IF NOT EXISTS jour (
                date TEXT PRIMARY KEY, capacite INTEGER);
            CREATE TABLE IF NOT EXISTS reservation (
                id INTEGER PRIMARY KEY, agriculteur TEXT REFERENCES agriculteur(id),
                date TEXT, quantite INTEGER, statut TEXT);
            CREATE TABLE IF NOT EXISTS penalite (
                id INTEGER PRIMARY KEY, agriculteur TEXT REFERENCES agriculteur(id),
                debut TEXT, fin TEXT, annulee INTEGER, motif_annulation TEXT);
        """)

    # --- agriculteurs --------------------------------------------------------
    def ajouter_agriculteur(self, agriculteur):
        self.base.execute("INSERT INTO agriculteur VALUES (?, ?, ?)",
                          (agriculteur.id, agriculteur.nom, agriculteur.adherent))
        self.base.commit()

    def lire_agriculteur(self, id):
        """L'agriculteur inscrit qui porte cet identifiant, ou None s'il n'est pas inscrit."""
        ligne = self.base.execute("SELECT * FROM agriculteur WHERE id = ?", (id,)).fetchone()
        if ligne is None:
            return None
        return Agriculteur(id=ligne["id"], nom=ligne["nom"], adherent=bool(ligne["adherent"]))

    # --- jours et capacité ---------------------------------------------------
    def fixer_capacite(self, date, capacite):
        """Change la capacité d'un jour (US-06, RM-13)."""
        self.base.execute("INSERT OR REPLACE INTO jour VALUES (?, ?)", (date.isoformat(), capacite))
        self.base.commit()

    def lire_jour(self, date):
        """Le jour, avec sa capacité (20 000 kg tant que personne ne l'a changée)."""
        ligne = self.base.execute("SELECT * FROM jour WHERE date = ?", (date.isoformat(),)).fetchone()
        return Jour(date=date, capacite=ligne["capacite"] if ligne else CAPACITE_NORMALE)

    # --- réservations --------------------------------------------------------
    def lire_reservations_du_jour(self, date):
        """Les réservations confirmées de tous les agriculteurs, un jour donné."""
        lignes = self.base.execute(
            "SELECT * FROM reservation WHERE date = ? AND statut = 'confirmée'",
            (date.isoformat(),)).fetchall()
        return [self._reservation(ligne) for ligne in lignes]

    def lire_reservations_de_l_agriculteur(self, agriculteur, du, au):
        """Les réservations confirmées d'un agriculteur entre deux dates (incluses)."""
        lignes = self.base.execute(
            "SELECT * FROM reservation WHERE agriculteur = ? AND statut = 'confirmée' "
            "AND date >= ? AND date <= ?",
            (agriculteur, du.isoformat(), au.isoformat())).fetchall()
        return [self._reservation(ligne) for ligne in lignes]

    def enregistrer(self, reservation):
        curseur = self.base.execute(
            "INSERT INTO reservation (agriculteur, date, quantite, statut) VALUES (?, ?, ?, ?)",
            (reservation.agriculteur, reservation.date.isoformat(), reservation.quantite,
             reservation.statut))
        self.base.commit()
        return reservation.model_copy(update={"id": curseur.lastrowid})

    # --- pénalités -----------------------------------------------------------
    def ajouter_penalite(self, penalite):
        self.base.execute(
            "INSERT INTO penalite (agriculteur, debut, fin, annulee, motif_annulation) "
            "VALUES (?, ?, ?, ?, ?)",
            (penalite.agriculteur, penalite.debut.isoformat(), penalite.fin.isoformat(),
             penalite.annulee, penalite.motif_annulation))
        self.base.commit()

    def lire_penalites(self, agriculteur):
        lignes = self.base.execute(
            "SELECT * FROM penalite WHERE agriculteur = ?", (agriculteur,)).fetchall()
        return [Penalite(agriculteur=l["agriculteur"],
                         debut=datetime.date.fromisoformat(l["debut"]),
                         fin=datetime.date.fromisoformat(l["fin"]),
                         annulee=bool(l["annulee"]), motif_annulation=l["motif_annulation"])
                for l in lignes]

    def _reservation(self, ligne):
        return Reservation(id=ligne["id"], agriculteur=ligne["agriculteur"],
                           date=datetime.date.fromisoformat(ligne["date"]),
                           quantite=ligne["quantite"], statut=ligne["statut"])
