"""Suite d'intégrité des trois lois (cahier des charges §1).

Exécutée à chaque build CI. Ces tests balaient l'API, le modèle de données et
le code source : ils doivent se renforcer à mesure que le backend grandit,
jamais s'affaiblir. Un test qui gêne ici est un signal produit, pas un obstacle.
"""

from pathlib import Path

from sqlalchemy import LargeBinary

from app.db import Base
from app.main import app
from tests.conftest import compte_pret_au_scan, lancer_scan

APP_DIR = Path(__file__).resolve().parents[1] / "app"

# La seule route de toute l'API autorisée à recevoir une image : le scan,
# alimenté par le flux liveness et verrouillé par jeton de titularité.
ROUTES_IMAGE_AUTORISEES = {("/scans", "post")}


def _operations():
    schema = app.openapi()
    for chemin, methodes in schema.get("paths", {}).items():
        for methode, operation in methodes.items():
            if isinstance(operation, dict):
                yield chemin, methode, operation


# ── Loi 1 — on ne cherche que son propre visage ──────────────────────────────


def test_loi1_seule_la_route_de_scan_accepte_une_image():
    acceptent_une_image = set()
    for chemin, methode, operation in _operations():
        contenus = operation.get("requestBody", {}).get("content", {})
        for type_mime in contenus:
            if type_mime.startswith(("multipart/", "image/")):
                acceptent_une_image.add((chemin, methode))
    assert acceptent_une_image <= ROUTES_IMAGE_AUTORISEES, (
        f"Routes non autorisées acceptant une image : "
        f"{acceptent_une_image - ROUTES_IMAGE_AUTORISEES} (Loi 1)"
    )


def test_loi1_le_scan_exige_le_jeton_de_titularite():
    schema = app.openapi()
    operation = schema["paths"]["/scans"]["post"]
    parametres = {p["name"].lower(): p for p in operation.get("parameters", [])}
    assert "x-jeton-titularite" in parametres, "Le scan doit exiger le jeton (Loi 1)"
    assert parametres["x-jeton-titularite"]["required"] is True


def test_loi1_aucun_parametre_url_d_image():
    interdits = ("image_url", "url_image", "photo_url", "url_photo")
    for chemin, methode, operation in _operations():
        for parametre in operation.get("parameters", []):
            nom = parametre.get("name", "").lower()
            assert nom not in interdits, (
                f"{methode.upper()} {chemin} accepte le paramètre {nom} (Loi 1)"
            )


def test_loi1_scan_refuse_sans_jeton(client):
    entetes, _ = compte_pret_au_scan(client)
    reponse = client.post(
        "/scans",
        files={"image_live": ("capture.jpg", b"octets", "image/jpeg")},
        headers=entetes,
    )
    assert reponse.status_code == 422  # en-tête obligatoire absent


def test_loi1_jeton_invalide_refuse(client):
    entetes, _ = compte_pret_au_scan(client)
    reponse = lancer_scan(client, entetes, "jeton-forge")
    assert reponse.status_code == 401


def test_loi1_jeton_a_usage_unique(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    jeton = nouveau_jeton()
    assert lancer_scan(client, entetes, jeton).status_code == 201
    assert lancer_scan(client, entetes, jeton).status_code == 401


# ── Loi 2 — on n'indexe jamais de visages tiers ──────────────────────────────


def test_loi2_aucune_reconnaissance_faciale_cote_serveur():
    """L'extraction d'embedding a lieu exclusivement sur l'appareil (TFLite).
    Un import de ce type côté serveur est le premier pas vers un index maison."""
    bibliotheques_interdites = (
        "face_recognition",
        "insightface",
        "deepface",
        "facenet",
        "dlib",
        "mediapipe",
    )
    for fichier in APP_DIR.rglob("*.py"):
        source = fichier.read_text(encoding="utf-8")
        for lib in bibliotheques_interdites:
            assert f"import {lib}" not in source and f"from {lib}" not in source, (
                f"{fichier.relative_to(APP_DIR)} importe {lib} (Loi 2)"
            )


# ── Loi 3 — la biométrie ne quitte pas l'appareil en clair ───────────────────


def test_loi3_aucun_champ_de_vecteur_en_clair():
    schema = app.openapi()
    for nom_schema, definition in schema.get("components", {}).get("schemas", {}).items():
        for propriete in definition.get("properties", {}):
            nom = propriete.lower()
            if any(mot in nom for mot in ("vecteur", "embedding", "gabarit", "template")):
                assert "chiffre" in nom, (
                    f"{nom_schema}.{propriete} expose un gabarit biométrique "
                    f"sans marquage de chiffrement (Loi 3)"
                )


def test_loi3_aucune_table_ne_contient_d_image():
    """§11 : aucune table ne contient d'image. La seule colonne binaire de tout
    le modèle est le vecteur chiffré des gabarits."""
    import app.modeles  # noqa: F401 — enregistre les modèles

    colonnes_binaires = []
    for table in Base.metadata.tables.values():
        for colonne in table.columns:
            assert not any(
                mot in colonne.name for mot in ("image", "photo", "apercu", "capture")
            ), f"{table.name}.{colonne.name} suggère un stockage d'image (§11)"
            if isinstance(colonne.type, LargeBinary):
                colonnes_binaires.append(f"{table.name}.{colonne.name}")
    assert colonnes_binaires == ["gabarits_biometriques.vecteur_chiffre"], (
        f"Colonnes binaires inattendues : {colonnes_binaires} (Loi 3)"
    )
