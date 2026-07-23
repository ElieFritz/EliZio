"""Suite d'intégrité des trois lois (cahier des charges §1).

Exécutée à chaque build CI. Ces tests balaient l'API et le code source :
ils doivent se renforcer à mesure que le backend grandit, jamais
s'affaiblir. Un test qui gêne ici est un signal produit, pas un obstacle.
"""

from pathlib import Path

from app.main import app

APP_DIR = Path(__file__).resolve().parents[1] / "app"


def _operations():
    schema = app.openapi()
    for chemin, methodes in schema.get("paths", {}).items():
        for methode, operation in methodes.items():
            if isinstance(operation, dict):
                yield chemin, methode, operation


# ── Loi 1 — on ne cherche que son propre visage ──────────────────────────────


def test_loi1_aucun_endpoint_n_accepte_d_image():
    """Aucune route n'accepte d'upload de fichier ni de contenu image.

    La seule image de recherche licite est la capture live validée sur
    l'appareil ; elle ne transite jamais. Un endpoint multipart ou image/*
    serait un chemin de traque.
    """
    for chemin, methode, operation in _operations():
        contenus = operation.get("requestBody", {}).get("content", {})
        for type_mime in contenus:
            assert not type_mime.startswith("multipart/"), (
                f"{methode.upper()} {chemin} accepte un upload de fichier (Loi 1)"
            )
            assert not type_mime.startswith("image/"), (
                f"{methode.upper()} {chemin} accepte un contenu image (Loi 1)"
            )


def test_loi1_aucun_parametre_url_d_image():
    """Aucune opération n'expose de paramètre du type url_image / image_url.

    Lancer une recherche depuis une URL fournie par le client contourne la
    vérification de titularité.
    """
    interdits = ("image_url", "url_image", "photo_url", "url_photo")
    for chemin, methode, operation in _operations():
        for parametre in operation.get("parameters", []):
            nom = parametre.get("name", "").lower()
            assert nom not in interdits, (
                f"{methode.upper()} {chemin} accepte le paramètre {nom} (Loi 1)"
            )


# ── Loi 2 — on n'indexe jamais de visages tiers ──────────────────────────────


def test_loi2_aucune_reconnaissance_faciale_cote_serveur():
    """Le serveur n'embarque aucune bibliothèque de reconnaissance faciale.

    L'extraction d'embedding a lieu exclusivement sur l'appareil (TFLite).
    Un import de ce type côté serveur est le premier pas vers un index
    maison de visages — le point de bascule juridique.
    """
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
    """Tout champ de schéma portant un vecteur biométrique est marqué chiffré.

    Le serveur ne doit connaître que `vecteur_chiffre` (bytea) ; un champ
    `vecteur`, `embedding` ou `gabarit` nu dans un contrat d'API signale
    une fuite de biométrie en clair.
    """
    schema = app.openapi()
    for nom_schema, definition in schema.get("components", {}).get("schemas", {}).items():
        for propriete in definition.get("properties", {}):
            nom = propriete.lower()
            if any(mot in nom for mot in ("vecteur", "embedding", "gabarit", "template")):
                assert "chiffre" in nom, (
                    f"{nom_schema}.{propriete} expose un gabarit biométrique "
                    f"sans marquage de chiffrement (Loi 3)"
                )
