from app.services.otp import SMSConsole
from tests.conftest import compte_pret_au_scan, creer_compte, lancer_scan


def test_creation_compte_et_profil(client):
    entetes = creer_compte(client)
    profil = client.get("/comptes/moi", headers=entetes).json()
    assert profil["plan"] == "gratuit"
    assert profil["mode_actuel"] == "veille"


def test_creation_refusee_sans_consentement(client):
    client.post("/comptes/otp/demander", json={"telephone": "+237600000009"})
    code = SMSConsole.derniers_envois["+237600000009"].split(" : ")[1]
    reponse = client.post(
        "/comptes/otp/verifier",
        json={"telephone": "+237600000009", "code": code, "consentement": False},
    )
    assert reponse.status_code == 400


def test_otp_incorrect_puis_verrouillage(client):
    client.post("/comptes/otp/demander", json={"telephone": "+237600000010"})
    for _ in range(5):
        reponse = client.post(
            "/comptes/otp/verifier",
            json={"telephone": "+237600000010", "code": "000000", "consentement": True},
        )
        assert reponse.status_code == 400
    reponse = client.post(
        "/comptes/otp/verifier",
        json={"telephone": "+237600000010", "code": "000000", "consentement": True},
    )
    assert reponse.status_code == 429


def test_droit_a_l_effacement(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    lancer_scan(client, entetes, nouveau_jeton())
    assert client.delete("/comptes/moi", headers=entetes).status_code == 204
    # Purge vérifiable : le compte n'existe plus.
    assert client.get("/comptes/moi", headers=entetes).status_code == 401


def test_suspension_apres_echecs_de_verification(client):
    entetes, _ = compte_pret_au_scan(client)
    for numero in range(5):
        reponse = client.post(
            "/verifications",
            json={
                "empreinte_appareil": "appareil-test",
                "defis_tires": ["a", "b", "c"],
                "score_vivacite": 0.1,
                "score_similarite": 0.1,
            },
            headers=entetes,
        )
        assert reponse.status_code == 403
    # Le compte est suspendu : revue manuelle obligatoire (§12.3).
    assert client.get("/comptes/moi", headers=entetes).status_code == 403
