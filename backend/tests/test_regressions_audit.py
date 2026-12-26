"""Non-régression des défauts relevés par l'audit : paiement, secrets, résultats
perdus, pannes de moteurs, effacement et renouvellement."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import func, select

from app import db as db_module
from app import modeles
from app.config import SECRET_JETONS_PAR_DEFAUT, Parametres, parametres
from app.moteurs import REGISTRE, MoteurRechercheInverse, MoteurSimule, ResultatBrut
from app.services import paiement
from app.services.orchestrateur import domaine_de, normaliser_url
from tests.conftest import (
    compte_pret_au_scan,
    creer_compte,
    lancer_scan,
    notifier_paiement,
)


@pytest.fixture()
def session(client):
    session = db_module._fabrique()
    yield session
    session.close()


def _souscrire(client, entetes, plan):
    return client.post(
        "/abonnements", json={"plan": plan, "moyen_paiement": "carte"}, headers=entetes
    ).json()["reference_paiement"]


def _plan(client, entetes):
    return client.get("/comptes/moi", headers=entetes).json()["plan"]


def _abonnement(session, reference):
    return session.scalar(
        select(modeles.Abonnement).where(modeles.Abonnement.reference_paiement == reference)
    )


def _expirer(session, reference):
    _abonnement(session, reference).periode_fin = datetime.now(UTC) - timedelta(days=1)
    session.commit()


# ── Webhook de paiement ──────────────────────────────────────────────────────


@pytest.mark.parametrize("entete", [{}, {"X-Signature": "0" * 64}, {"X-Signature": b"\xe9"}])
def test_webhook_sans_signature_valide_refuse(client, entete):
    entetes = creer_compte(client)
    reference = _souscrire(client, entetes, "famille")
    reponse = client.post(
        "/paiements/webhook", json={"reference": reference, "statut": "succes"}, headers=entete
    )
    assert reponse.status_code == 401
    assert _plan(client, entetes) == "gratuit"


def test_webhook_refuse_tout_sans_secret_configure(client, monkeypatch):
    entetes = creer_compte(client)
    reference = _souscrire(client, entetes, "famille")
    monkeypatch.setattr(parametres, "secret_webhook_paiement", None)
    assert notifier_paiement(client, reference).status_code == 401


def test_webhook_rejoue_ne_prolonge_pas_l_abonnement(client, session):
    entetes = creer_compte(client)
    reference = _souscrire(client, entetes, "protection")
    notifier_paiement(client, reference)
    _expirer(session, reference)
    fin = _abonnement(session, reference).periode_fin
    assert notifier_paiement(client, reference).status_code == 200
    session.expire_all()
    assert _abonnement(session, reference).periode_fin.replace(tzinfo=None) == fin.replace(
        tzinfo=None
    )


# ── Secret des jetons ────────────────────────────────────────────────────────


@pytest.mark.parametrize("secret", [SECRET_JETONS_PAR_DEFAUT, "trop-court"])
def test_demarrage_refuse_avec_un_secret_faible(secret):
    with pytest.raises(RuntimeError):
        Parametres(_env_file=None, secret_jetons=secret).verifier_secrets()
    Parametres(_env_file=None, secret_jetons=secret, environnement="dev").verifier_secrets()


def test_le_demarrage_de_l_api_verifie_les_secrets(monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import app

    monkeypatch.setattr(parametres, "secret_jetons", SECRET_JETONS_PAR_DEFAUT)
    with pytest.raises(RuntimeError), TestClient(app):
        pass


# ── Dédoublonnage ────────────────────────────────────────────────────────────


def test_contenus_distincts_jamais_fusionnes(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [
        ResultatBrut(url="https://facebook.com/photo.php?fbid=1"),
        ResultatBrut(url="https://facebook.com/photo.php?fbid=2"),
        ResultatBrut(url="https://instagram.com/p/AbC"),
        ResultatBrut(url="https://instagram.com/p/aBc"),
    ]
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    assert len(reponse.json()["correspondances"]) == 4


def test_vrais_doublons_toujours_fusionnes():
    assert (
        normaliser_url("https://WWW.Blog.example/a/?b=2&a=1&utm_source=x&fbclid=y")
        == normaliser_url("http://blog.example/a?a=1&b=2")
    )
    assert domaine_de("https://www.Blog.example?a=1") == "blog.example"


# ── Pannes de moteurs ────────────────────────────────────────────────────────


class MoteurEnPanne(MoteurRechercheInverse):
    nom = "panne"

    def rechercher(self, image):
        raise RuntimeError("indisponible")


def test_panne_totale_signalee_et_non_decomptee(client, monkeypatch):
    monkeypatch.setitem(REGISTRE, "panne", MoteurEnPanne)
    entetes, nouveau_jeton = compte_pret_au_scan(client)

    monkeypatch.setattr(parametres, "moteurs_recherche", "panne")
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    assert reponse.json()["scan"]["statut"] == "echec"
    composantes = client.get("/score", headers=entetes).json()["composantes"]
    assert composantes["couverture_veille"] == 0  # un scan raté ne protège pas

    # Le scan gratuit du mois reste disponible ; une panne partielle le consomme.
    monkeypatch.setattr(parametres, "moteurs_recherche", "simule,panne")
    reponse = lancer_scan(client, entetes, nouveau_jeton())
    assert reponse.status_code == 201
    assert reponse.json()["scan"]["statut"] == "partiel"
    assert lancer_scan(client, entetes, nouveau_jeton()).status_code == 402


# ── Droit à l'effacement ─────────────────────────────────────────────────────


def test_effacement_supprime_fichiers_otp_et_lien_famille(
    client, session, monkeypatch, tmp_path
):
    monkeypatch.setattr(parametres, "stockage_dossiers", tmp_path)
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    entetes_membre = creer_compte(client, "+237600000002")
    notifier_paiement(client, _souscrire(client, entetes, "famille"))
    client.post("/famille/membres", json={"telephone": "+237600000002"}, headers=entetes)

    MoteurSimule.resultats = [ResultatBrut(url="https://blog.example/a")]
    scan = lancer_scan(client, entetes, nouveau_jeton()).json()
    dossier = client.post(
        "/dossiers-preuve",
        json={"correspondance_ids": [scan["correspondances"][0]["id"]]},
        headers=entetes,
    ).json()
    chemin = Path(session.get(modeles.DossierPreuve, dossier["id"]).chemin_document)
    assert chemin.exists()

    assert client.delete("/comptes/moi", headers=entetes).status_code == 204
    session.expire_all()
    assert not chemin.exists()
    telephones = session.scalars(select(modeles.CodeOTP.telephone)).all()
    assert telephones == ["+237600000002"]  # seul le code de l'autre compte reste
    assert client.get("/comptes/moi", headers=entetes_membre).status_code == 200
    assert session.scalar(
        select(func.count()).select_from(modeles.Utilisateur).where(
            modeles.Utilisateur.famille_proprietaire_id.is_not(None)
        )
    ) == 0


def test_compte_suspendu_garde_urgence_et_effacement_seulement(client, session):
    entetes, _ = compte_pret_au_scan(client)
    session.scalar(select(modeles.Utilisateur)).statut = "suspendu"
    session.commit()

    assert client.post("/urgence/activer", headers=entetes).status_code == 200
    # La suspension protège la Loi 1 : aucune vérification, aucun scan.
    assert client.get("/comptes/moi", headers=entetes).status_code == 403
    assert lancer_scan(client, entetes, "jeton").status_code == 403
    assert client.delete("/comptes/moi", headers=entetes).status_code == 204


# ── Renouvellement ───────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("nouveau_plan", "frequence"),
    [("protection", "quotidienne"), ("essentiel", "hebdomadaire")],
)
def test_expiration_conserve_le_plan_encore_paye(client, session, nouveau_plan, frequence):
    entetes = creer_compte(client)
    ancien = _souscrire(client, entetes, "protection")
    notifier_paiement(client, _souscrire(client, entetes, nouveau_plan))
    notifier_paiement(client, ancien)  # plan courant : protection
    client.put("/veille", json={"frequence": "quotidienne"}, headers=entetes)

    _expirer(session, ancien)
    paiement.appliquer_expirations(session)
    session.commit()
    profil = client.get("/comptes/moi", headers=entetes).json()
    assert (profil["plan"], profil["frequence_veille"]) == (nouveau_plan, frequence)


def test_expiration_sans_renouvellement_revient_au_gratuit(client, session):
    entetes = creer_compte(client)
    reference = _souscrire(client, entetes, "protection")
    notifier_paiement(client, reference)
    _expirer(session, reference)
    assert paiement.appliquer_expirations(session) == 1
    session.commit()
    assert _plan(client, entetes) == "gratuit"
