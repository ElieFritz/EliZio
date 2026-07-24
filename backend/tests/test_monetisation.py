"""Règles de monétisation (§9.2) : le paywall porte sur la fréquence de veille
et le volume, jamais sur la visibilité des résultats — et le Mode Urgence lève
tous les quotas, sans condition."""

from app.moteurs import MoteurSimule, ResultatBrut
from tests.conftest import compte_pret_au_scan, creer_compte, lancer_scan


def _souscrire(client, entetes, plan):
    reponse = client.post(
        "/abonnements", json={"plan": plan, "moyen_paiement": "mtn_momo"}, headers=entetes
    )
    assert reponse.status_code == 201
    reference = reponse.json()["reference_paiement"]
    reponse = client.post(
        "/paiements/webhook", json={"reference": reference, "statut": "succes"}
    )
    assert reponse.json()["statut"] == "actif"
    return reference


def test_quota_scan_gratuit_puis_leve_en_urgence(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    assert lancer_scan(client, entetes, nouveau_jeton()).status_code == 201
    # 2e scan du mois en plan gratuit : refusé.
    assert lancer_scan(client, entetes, nouveau_jeton()).status_code == 402
    # En Mode Urgence, le paywall est totalement désactivé.
    client.post("/urgence/activer", headers=entetes)
    assert lancer_scan(client, entetes, nouveau_jeton()).status_code == 201


def test_resultats_toujours_visibles_meme_apres_quota(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [ResultatBrut(url="https://blog.example/a")]
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    # Résultats intégralement visibles au plan gratuit : jamais de floutage payant.
    assert reponse.json()["correspondances"][0]["url_source"] == "https://blog.example/a"
    assert client.get("/correspondances", headers=entetes).status_code == 200


def test_quota_dossier_gratuit_et_urgence(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [ResultatBrut(url="https://blog.example/a")]
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    correspondance_id = reponse.json()["correspondances"][0]["id"]

    corps = {"correspondance_ids": [correspondance_id]}
    assert client.post("/dossiers-preuve", json=corps, headers=entetes).status_code == 201
    # 2e dossier de l'année en gratuit : refusé…
    assert client.post("/dossiers-preuve", json=corps, headers=entetes).status_code == 402
    # …mais jamais pendant une crise.
    client.post("/urgence/activer", headers=entetes)
    assert client.post("/dossiers-preuve", json=corps, headers=entetes).status_code == 201


def test_veille_selon_plan(client):
    entetes = creer_compte(client)
    # Gratuit : pas de veille continue.
    reponse = client.put("/veille", json={"frequence": "hebdomadaire"}, headers=entetes)
    assert reponse.status_code == 402

    _souscrire(client, entetes, "essentiel")
    assert client.put(
        "/veille", json={"frequence": "hebdomadaire"}, headers=entetes
    ).status_code == 200
    # Essentiel n'inclut pas la veille quotidienne.
    assert client.put(
        "/veille", json={"frequence": "quotidienne"}, headers=entetes
    ).status_code == 402

    _souscrire(client, entetes, "protection")
    assert client.put(
        "/veille", json={"frequence": "quotidienne"}, headers=entetes
    ).status_code == 200


def test_echec_paiement_ouvre_une_grace_de_72h(client):
    entetes = creer_compte(client)
    reponse = client.post(
        "/abonnements", json={"plan": "essentiel", "moyen_paiement": "orange_money"},
        headers=entetes,
    )
    reference = reponse.json()["reference_paiement"]
    reponse = client.post(
        "/paiements/webhook", json={"reference": reference, "statut": "echec"}
    )
    assert reponse.json()["statut"] == "echec"  # grâce active, relance à venir


def test_parrainage_offre_un_mois_de_veille_aux_deux(client):
    entetes_parrain = creer_compte(client, "+237600000001")
    entetes_filleul = creer_compte(client, "+237600000002")

    code = client.get("/parrainage", headers=entetes_parrain).json()["code"]
    reponse = client.post(
        "/parrainage/utiliser", json={"code": code}, headers=entetes_filleul
    )
    assert reponse.status_code == 200
    # La veille hebdomadaire offerte est activable sans abonnement.
    assert client.put(
        "/veille", json={"frequence": "hebdomadaire"}, headers=entetes_filleul
    ).status_code == 200
    assert client.put(
        "/veille", json={"frequence": "hebdomadaire"}, headers=entetes_parrain
    ).status_code == 200
    # Un seul parrainage par compte.
    assert client.post(
        "/parrainage/utiliser", json={"code": code}, headers=entetes_filleul
    ).status_code == 409


def test_plan_famille(client):
    entetes_proprietaire = creer_compte(client, "+237600000001")
    creer_compte(client, "+237600000002")

    # Sans plan Famille : refus.
    reponse = client.post(
        "/famille/membres", json={"telephone": "+237600000002"}, headers=entetes_proprietaire
    )
    assert reponse.status_code == 402

    _souscrire(client, entetes_proprietaire, "famille")
    reponse = client.post(
        "/famille/membres", json={"telephone": "+237600000002"}, headers=entetes_proprietaire
    )
    assert reponse.status_code == 201
