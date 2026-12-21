"""US-02 — Réserver un jour de livraison : un test par critère d'acceptation
(docs/stories/US-02-reserver-un-jour-de-livraison.md, section « Critères d'acceptation »).
Chaque test suit « Étant donné… quand… alors… » : la situation est dans conftest.py."""
import datetime

import datetime as _dt
from conftest import AMEL, BRAHIM, CHERIF

LUN_7_1200 = _dt.datetime(2026, 12, 7, 12, 0)


def reserver(client, qui, date, quantite):
    return client.post("/reservations", json={"agriculteur": qui, "date": date, "quantite": quantite})


def total_reserve(depot, date):
    return sum(r.quantite for r in depot.lire_reservations_du_jour(datetime.date.fromisoformat(date)))


def test_critere_1_reservation_confirmee_immediatement(client, depot):
    # Étant donné : Amel est inscrite et n'a aucune réservation
    avant = total_reserve(depot, "2026-12-09")
    # Quand : elle réserve 3 000 kg pour le mercredi 9 décembre
    reponse = reserver(client, AMEL, "2026-12-09", 3000)
    # Alors : la réservation est confirmée immédiatement et le jour compte 3 000 kg de plus
    assert reponse.status_code == 201
    assert reponse.json()["statut"] == "confirmée"
    assert total_reserve(depot, "2026-12-09") == avant + 3000


def test_critere_2_capacite_atteinte_pile(client, depot):
    # Étant donné : le jeudi 10 décembre a 18 000 kg réservés
    assert total_reserve(depot, "2026-12-10") == 18_000
    # Quand : Amel réserve 2 000 kg pour ce jour
    reponse = reserver(client, AMEL, "2026-12-10", 2000)
    # Alors : la réservation est confirmée (total 20 000 kg)
    assert reponse.status_code == 201
    assert total_reserve(depot, "2026-12-10") == 20_000


def test_critere_3_capacite_depassee(client, depot):
    # Étant donné : le jeudi 10 décembre a 18 000 kg réservés
    # Quand : Amel réserve 2 001 kg pour ce jour
    reponse = reserver(client, AMEL, "2026-12-10", 2001)
    # Alors : refusée, avec un message sur la capacité du jour
    assert reponse.status_code == 409
    assert "capacité du jour est dépassée" in reponse.json()["message"]
    assert total_reserve(depot, "2026-12-10") == 18_000  # rien n'a été enregistré


def test_critere_4_capacite_reduite(client):
    # Étant donné : le vendredi 11 décembre a une capacité réduite à 12 000 kg avec 10 000 kg réservés
    # Quand : Amel réserve 2 500 kg pour ce jour
    reponse = reserver(client, AMEL, "2026-12-11", 2500)
    # Alors : refusée, avec un message sur la capacité du jour
    assert reponse.status_code == 409
    assert "capacité du jour est dépassée" in reponse.json()["message"]


def test_critere_5_plus_de_5000_kg(client):
    # Étant donné : le mercredi 9 décembre est libre
    # Quand : Amel réserve 5 001 kg pour ce jour
    reponse = reserver(client, AMEL, "2026-12-09", 5001)
    # Alors : refusée, avec un message « entre 300 et 5 000 kg »
    assert reponse.status_code == 400
    assert "entre 300 et 5 000 kg" in reponse.json()["message"]


def test_critere_6_moins_de_1000_kg_en_semaine(client):
    # Étant donné : le mercredi 9 décembre est libre
    # Quand : Amel réserve 999 kg pour ce jour
    reponse = reserver(client, AMEL, "2026-12-09", 999)
    # Alors : refusée, avec un message « au moins 1 000 kg » et la mention du samedi
    assert reponse.status_code == 400
    message = reponse.json()["message"]
    assert "au moins 1 000 kg" in message
    assert "samedi" in message


def test_critere_7_fermeture_la_veille_a_12h(fabrique_client):
    # Étant donné : nous sommes le lundi 7 décembre à 12h00
    client = fabrique_client(LUN_7_1200)
    # Quand : Amel réserve 2 000 kg pour le mardi 8 décembre
    reponse = reserver(client, AMEL, "2026-12-08", 2000)
    # Alors : refusée, avec un message sur la fermeture la veille à 12h00
    assert reponse.status_code == 400
    assert "ferment la veille à 12h00" in reponse.json()["message"]


def test_critere_8_trop_a_l_avance(client):
    # Étant donné : nous sommes le lundi 7 décembre
    # Quand : Amel réserve 2 000 kg pour le mardi 15 décembre
    reponse = reserver(client, AMEL, "2026-12-15", 2000)
    # Alors : refusée, avec un message « au plus 7 jours à l'avance »
    assert reponse.status_code == 409
    assert "au plus 7 jours à l'avance" in reponse.json()["message"]


def test_critere_9_deux_livraisons_par_semaine(client):
    # Étant donné : Brahim a déjà 2 réservations du lundi 7 au dimanche 13 décembre
    # Quand : il réserve 1 500 kg pour le jeudi 10 décembre
    reponse = reserver(client, BRAHIM, "2026-12-10", 1500)
    # Alors : refusée, avec un message « 2 livraisons par semaine »
    assert reponse.status_code == 409
    assert "2 livraisons par semaine" in reponse.json()["message"]


def test_critere_10_penalite_limite_a_1000_kg(client):
    # Étant donné : Chérif a une pénalité jusqu'au 22 décembre
    # Quand : il réserve 1 500 kg pour le vendredi 11 décembre
    reponse = reserver(client, CHERIF, "2026-12-11", 1500)
    # Alors : refusée, avec un message sur la limite de 1 000 kg jusqu'au 22 décembre
    assert reponse.status_code == 409
    message = reponse.json()["message"]
    assert "limite ses réservations à 1 000 kg" in message
    assert "22 décembre" in message
