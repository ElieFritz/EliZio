"""Moteur de retrait (F2.3, §10.5).

Modèles de signalement par plateforme dans une table de configuration
versionnée (ici en code, versionnée par git). Suivi d'état :
envoye -> accuse_reception -> en_examen -> retire | refuse.
Relance automatique à J+7 et J+21.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles import Correspondance, DemandeRetrait, Utilisateur

TRANSITIONS = {
    "envoye": {"accuse_reception", "en_examen", "retire", "refuse"},
    "accuse_reception": {"en_examen", "retire", "refuse"},
    "en_examen": {"retire", "refuse"},
    "retire": set(),
    "refuse": set(),
}

MODELES_SIGNALEMENT: dict[str, dict] = {
    "meta": {
        "canal": "formulaire",
        "gabarit": (
            "Signalement d'utilisation non consentie d'une image.\n"
            "URL concernée : {url}\nPremière détection : {date}.\n"
            "Je suis la personne représentée et je n'ai pas consenti à cette "
            "publication. Je demande son retrait au titre de vos règles sur "
            "l'usurpation d'identité et l'exploitation d'images intimes."
        ),
    },
    "tiktok": {
        "canal": "formulaire",
        "gabarit": (
            "Signalement : contenu représentant ma personne publié sans mon "
            "consentement.\nURL : {url}\nDétecté le : {date}.\n"
            "Demande de retrait au titre des règles communautaires."
        ),
    },
    "google": {
        "canal": "formulaire",
        "gabarit": (
            "Demande de désindexation d'un contenu me représentant publié sans "
            "consentement.\nURL : {url}\nDétecté le : {date}."
        ),
    },
    "hebergeur": {
        "canal": "email",
        "gabarit": (
            "Notification de retrait (DMCA / droit à l'image).\n"
            "URL du contenu : {url}\nDate de constat : {date}.\n"
            "Le contenu représente ma personne et est publié sans mon consentement. "
            "Je demande son retrait sous les délais légaux. Un dossier de preuve "
            "horodaté est disponible sur demande."
        ),
    },
}


def creer_demande(
    db: Session, utilisateur: Utilisateur, correspondance: Correspondance, plateforme: str
) -> DemandeRetrait:
    if plateforme not in MODELES_SIGNALEMENT:
        raise HTTPException(400, f"Plateforme inconnue : {plateforme}")
    modele = MODELES_SIGNALEMENT[plateforme]
    demande = DemandeRetrait(
        correspondance_id=correspondance.id,
        utilisateur_id=utilisateur.id,
        plateforme=plateforme,
        canal=modele["canal"],
        texte_signalement=modele["gabarit"].format(
            url=correspondance.url_source,
            date=correspondance.premiere_detection.date().isoformat(),
        ),
    )
    correspondance.statut = "signale"
    db.add(demande)
    db.flush()
    return demande


def changer_statut(db: Session, demande: DemandeRetrait, statut: str) -> DemandeRetrait:
    if statut not in TRANSITIONS.get(demande.statut, set()):
        raise HTTPException(400, f"Transition {demande.statut} -> {statut} invalide")
    demande.statut = statut
    if statut in ("retire", "refuse"):
        demande.resolu_le = datetime.now(UTC)
        if statut == "retire":
            correspondance = db.get(Correspondance, demande.correspondance_id)
            if correspondance is not None:
                correspondance.statut = "retire"
    db.flush()
    return demande


def relancer_dues(db: Session) -> int:
    """Relances J+7 puis J+21 — appelée par le worker de tâches planifiées."""
    maintenant = datetime.now(UTC)
    demandes = db.scalars(
        select(DemandeRetrait).where(
            DemandeRetrait.statut.in_(["envoye", "accuse_reception", "en_examen"]),
            DemandeRetrait.relances < 2,
        )
    ).all()
    relancees = 0
    for demande in demandes:
        envoye_le = (
            demande.envoye_le
            if demande.envoye_le.tzinfo
            else demande.envoye_le.replace(tzinfo=UTC)
        )
        echeance = envoye_le + timedelta(days=7 if demande.relances == 0 else 21)
        if maintenant >= echeance:
            demande.relances += 1
            demande.relance_le = maintenant
            relancees += 1
    db.flush()
    return relancees
