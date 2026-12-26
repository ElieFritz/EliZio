import base64
import hashlib
import hmac
import json
import os

os.environ["LIZIO_BASE_DE_DONNEES_URL"] = "sqlite://"  # avant l'import de app.config
os.environ["LIZIO_SECRET_JETONS"] = "secret-de-test-" + "0" * 32
os.environ["LIZIO_SECRET_WEBHOOK_PAIEMENT"] = "secret-webhook-de-test"

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.moteurs import MoteurSimule
from app.services.otp import SMSConsole
from app.services.veille import VeilleNomSimulee


@pytest.fixture()
def client():
    MoteurSimule.resultats = []
    VeilleNomSimulee.resultats = {}
    SMSConsole.derniers_envois = {}
    # Le cycle de vie ré-initialise une base en mémoire neuve à chaque test.
    with TestClient(app) as client:
        yield client


def creer_compte(client, telephone="+237600000001") -> dict:
    """Crée un compte (OTP + consentement) et retourne les en-têtes de session."""
    reponse = client.post("/comptes/otp/demander", json={"telephone": telephone})
    assert reponse.status_code == 204
    code = SMSConsole.derniers_envois[telephone].split(" : ")[1]
    reponse = client.post(
        "/comptes/otp/verifier",
        json={"telephone": telephone, "code": code, "consentement": True},
    )
    assert reponse.status_code == 200
    return {"Authorization": f"Bearer {reponse.json()['jeton']}"}


def notifier_paiement(client, reference, statut="succes"):
    """Webhook signé, comme l'agrégateur."""
    corps = json.dumps({"reference": reference, "statut": statut}).encode()
    signature = hmac.new(b"secret-webhook-de-test", corps, hashlib.sha256).hexdigest()
    return client.post(
        "/paiements/webhook",
        content=corps,
        headers={"Content-Type": "application/json", "X-Signature": signature},
    )


def enroler(client, entetes) -> None:
    reponse = client.put(
        "/gabarits",
        json={
            "vecteur_chiffre": base64.b64encode(b"vecteur-chiffre-de-test").decode(),
            "version_modele": "mobilefacenet-v1",
            "algo_chiffrement": "aes-256-gcm",
        },
        headers=entetes,
    )
    assert reponse.status_code == 204


def obtenir_jeton_titularite(client, entetes) -> str:
    reponse = client.post(
        "/verifications",
        json={
            "empreinte_appareil": "appareil-test",
            "defis_tires": ["rotation_gauche", "clignement", "sourire"],
            "score_vivacite": 0.9,
            "score_similarite": 0.9,
        },
        headers=entetes,
    )
    assert reponse.status_code == 200, reponse.text
    return reponse.json()["jeton_titularite"]


def lancer_scan(client, entetes, jeton):
    return client.post(
        "/scans",
        files={"image_live": ("capture.jpg", b"octets-capture-liveness", "image/jpeg")},
        headers={**entetes, "X-Jeton-Titularite": jeton},
    )


def compte_pret_au_scan(client, telephone="+237600000001"):
    """Compte + enrôlement ; retourne (entetes, fabrique_de_jetons)."""
    entetes = creer_compte(client, telephone)
    enroler(client, entetes)
    return entetes, lambda: obtenir_jeton_titularite(client, entetes)
