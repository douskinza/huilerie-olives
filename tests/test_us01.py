"""US-01 — Voir les jours disponibles : le test de son critère d'acceptation
(docs/stories/US-01-voir-jours-disponibles.md)."""
from conftest import AMEL


def test_jour_complet_n_apparait_pas(client):
    # Étant donné : le jeudi 10 décembre a déjà 20 000 kg réservés
    #   (18 000 kg dans conftest.py, plus 2 000 kg réservés ici)
    assert client.post("/reservations", json={
        "agriculteur": AMEL, "date": "2026-12-10", "quantite": 2000}).status_code == 201
    # Quand : je consulte les jours disponibles le lundi 7 décembre
    reponse = client.get("/jours/disponibles", params={"agriculteur": AMEL})
    # Alors : le jeudi 10 décembre n'apparaît pas dans la liste
    assert reponse.status_code == 200
    dates = [jour["date"] for jour in reponse.json()]
    assert "2026-12-10" not in dates
    assert "2026-12-09" in dates  # un jour libre apparaît, avec sa capacité restante
