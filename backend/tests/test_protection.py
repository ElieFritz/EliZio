"""Score, quêtes, retraits, NCII, veille par nom."""

from datetime import UTC, datetime, timedelta

from app import db as db_module
from app.moteurs import MoteurSimule, ResultatBrut
from app.services.retrait import relancer_dues
from app.services.veille import VeilleNomSimulee, executer_veilles_dues
from tests.conftest import compte_pret_au_scan, creer_compte, lancer_scan


def test_score_et_actions_recommandees(client):
    entetes = creer_compte(client)
    score = client.get("/score", headers=entetes).json()
    # Sans déclarations ni veille : exposition (35) + réactivité (10) seulement.
    assert score["valeur"] == 45
    assert score["statut"] == "Couvert"
    assert any("privé" in action for action in score["actions"])


def test_quetes_ordre_et_effet_sur_le_score(client):
    entetes = creer_compte(client)
    # La quête 2 du parcours est verrouillée tant que la 1 n'est pas faite.
    reponse = client.post("/quetes/activer_2fa/completer", headers=entetes)
    assert reponse.status_code == 409

    reponse = client.post("/quetes/verrouiller_comptes/completer", headers=entetes)
    assert reponse.status_code == 200
    assert reponse.json()["score"] == 70  # +25 verrouillage

    reponse = client.post("/quetes/activer_2fa/completer", headers=entetes)
    assert reponse.json()["score"] == 90  # +20 2FA
    assert client.get("/score", headers=entetes).json()["statut"] == "Blindé"

    # Rejouer une quête accomplie est refusé (pas de farming de score).
    assert client.post(
        "/quetes/verrouiller_comptes/completer", headers=entetes
    ).status_code == 409


def test_score_baisse_puis_remonte_apres_traitement(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [ResultatBrut(url="https://pinterest.com/epingle/123")]
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    correspondance = reponse.json()["correspondances"][0]
    assert correspondance["gravite"] == "preoccupant"

    score_avant = client.get("/score", headers=entetes).json()["valeur"]
    client.patch(
        f"/correspondances/{correspondance['id']}",
        json={"statut": "ignore"},
        headers=entetes,
    )
    score_apres = client.get("/score", headers=entetes).json()["valeur"]
    assert score_apres > score_avant


def test_retrait_cycle_de_vie(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [ResultatBrut(url="https://blog.example/page")]
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    correspondance_id = reponse.json()["correspondances"][0]["id"]

    reponse = client.post(
        f"/correspondances/{correspondance_id}/retraits",
        json={"plateforme": "hebergeur"},
        headers=entetes,
    )
    assert reponse.status_code == 201
    retrait_id = reponse.json()["id"]
    assert "blog.example" in reponse.json()["texte_signalement"]

    assert client.patch(
        f"/retraits/{retrait_id}", json={"statut": "en_examen"}, headers=entetes
    ).status_code == 200
    assert client.patch(
        f"/retraits/{retrait_id}", json={"statut": "retire"}, headers=entetes
    ).status_code == 200
    # Transition invalide depuis un état terminal.
    assert client.patch(
        f"/retraits/{retrait_id}", json={"statut": "en_examen"}, headers=entetes
    ).status_code == 400

    correspondances = client.get("/correspondances", headers=entetes).json()
    assert correspondances[0]["statut"] == "retire"


def test_relances_j7(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [ResultatBrut(url="https://blog.example/page")]
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    correspondance_id = reponse.json()["correspondances"][0]["id"]
    client.post(
        f"/correspondances/{correspondance_id}/retraits",
        json={"plateforme": "google"},
        headers=entetes,
    )

    session = db_module._fabrique()
    try:
        from app.modeles import DemandeRetrait

        demande = session.query(DemandeRetrait).one()
        demande.envoye_le = datetime.now(UTC) - timedelta(days=8)
        session.commit()
        assert relancer_dues(session) == 1
        session.commit()
    finally:
        session.close()

    retraits = client.get("/retraits", headers=entetes).json()
    assert retraits[0]["relances"] == 1


def test_ncii_hash_uniquement(client):
    entetes = creer_compte(client)
    # Une empreinte hexadécimale valide passe.
    reponse = client.post(
        "/ncii/empreintes",
        json={"empreinte": "a" * 64, "algo": "pdq", "consentement": True},
        headers=entetes,
    )
    assert reponse.status_code == 201
    # Tout ce qui n'est pas une empreinte est refusé (jamais une image).
    assert client.post(
        "/ncii/empreintes",
        json={"empreinte": "data:image/jpeg;base64,AAAA", "algo": "pdq", "consentement": True},
        headers=entetes,
    ).status_code == 400
    # Sans consentement explicite : refus.
    assert client.post(
        "/ncii/empreintes",
        json={"empreinte": "b" * 64, "algo": "pdq", "consentement": False},
        headers=entetes,
    ).status_code == 400


def test_veille_par_nom_et_alertes(client):
    entetes = creer_compte(client)
    reponse = client.post(
        "/abonnements", json={"plan": "protection", "moyen_paiement": "carte"},
        headers=entetes,
    )
    client.post(
        "/paiements/webhook",
        json={"reference": reponse.json()["reference_paiement"], "statut": "succes"},
    )
    client.put("/veille", json={"frequence": "quotidienne"}, headers=entetes)
    client.post(
        "/veille/identites", json={"valeur": "mon-pseudo", "type": "pseudonyme"},
        headers=entetes,
    )
    VeilleNomSimulee.resultats = {
        "mon-pseudo": [{"url": "https://pinterest.com/tableau/x", "titre": "tableau"}]
    }

    session = db_module._fabrique()
    try:
        assert executer_veilles_dues(session) == 1
        session.commit()
        # La veille ne relance pas avant la prochaine échéance.
        assert executer_veilles_dues(session) == 0
    finally:
        session.close()

    correspondances = client.get("/correspondances", headers=entetes).json()
    assert correspondances[0]["domaine"] == "pinterest.com"

    alertes = client.get("/alertes", headers=entetes).json()
    assert len(alertes) == 1
    assert alertes[0]["gravite"] == "preoccupant"

    alerte_id = alertes[0]["id"]
    assert client.post(f"/alertes/{alerte_id}/traiter", headers=entetes).status_code == 200
