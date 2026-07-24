"""Enrôlement (F1.2) et vérification de titularité (F1.3, §10.2).

Le serveur ne reçoit que le vecteur chiffré (Loi 3). La comparaison au gabarit
a lieu sur l'appareil ; le serveur revérifie les seuils déclarés et émet le
jeton de titularité. Échecs répétés => suspension automatique (§12.3).
"""

from __future__ import annotations

import base64
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.config import parametres
from app.db import obtenir_session
from app.modeles import GabaritBiometrique, SessionVerification, Utilisateur
from app.securite import emettre_jeton_titularite, utilisateur_courant

routeur = APIRouter(tags=["biometrie"])


class Enrolement(BaseModel):
    # Vecteur chiffré sur l'appareil (clé Keystore / Secure Enclave), en base64.
    vecteur_chiffre: str
    version_modele: str
    algo_chiffrement: str


class DemandeVerification(BaseModel):
    empreinte_appareil: str
    defis_tires: list[str] = Field(min_length=3)
    score_vivacite: float = Field(ge=0, le=1)
    score_similarite: float = Field(ge=0, le=1)


@routeur.put("/gabarits", status_code=204)
def enroler(
    demande: Enrolement,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> None:
    try:
        vecteur = base64.b64decode(demande.vecteur_chiffre, validate=True)
    except Exception as erreur:
        raise HTTPException(400, "vecteur_chiffre doit être du base64 valide") from erreur

    db.execute(
        delete(GabaritBiometrique).where(GabaritBiometrique.utilisateur_id == utilisateur.id)
    )
    db.add(
        GabaritBiometrique(
            utilisateur_id=utilisateur.id,
            vecteur_chiffre=vecteur,
            version_modele=demande.version_modele,
            algo_chiffrement=demande.algo_chiffrement,
            expire_le=datetime.now(UTC) + timedelta(days=730),  # rétention max 24 mois
        )
    )
    db.flush()


@routeur.delete("/gabarits", status_code=204)
def supprimer_gabarit(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> None:
    db.execute(
        delete(GabaritBiometrique).where(GabaritBiometrique.utilisateur_id == utilisateur.id)
    )


@routeur.post("/verifications")
def verifier_titularite(
    demande: DemandeVerification,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    gabarit = db.scalar(
        select(GabaritBiometrique).where(GabaritBiometrique.utilisateur_id == utilisateur.id)
    )
    if gabarit is None:
        raise HTTPException(409, "Aucun gabarit enrôlé — refaire l'enrôlement.")

    succes = (
        demande.score_similarite >= parametres.seuil_similarite
        and demande.score_vivacite >= parametres.seuil_vivacite
    )
    session = SessionVerification(
        utilisateur_id=utilisateur.id,
        empreinte_appareil=demande.empreinte_appareil,
        defis_tires=demande.defis_tires,
        score_vivacite=demande.score_vivacite,
        score_similarite=demande.score_similarite,
        resultat="succes" if succes else "echec",
    )
    db.add(session)
    db.flush()

    if not succes:
        echecs = db.scalar(
            select(func.count()).select_from(SessionVerification).where(
                SessionVerification.utilisateur_id == utilisateur.id,
                SessionVerification.resultat == "echec",
                SessionVerification.cree_le >= datetime.now(UTC) - timedelta(hours=24),
            )
        )
        if echecs >= parametres.echecs_verification_avant_suspension:
            # Détection de contournement de la Loi 1 : suspension + revue manuelle.
            utilisateur.statut = "suspendu"
        # Commit immédiat : la trace d'échec et la suspension doivent survivre
        # au rollback déclenché par l'erreur HTTP (§12.3).
        db.commit()
        if utilisateur.statut == "suspendu":
            raise HTTPException(403, "Compte suspendu après échecs répétés — revue manuelle.")
        raise HTTPException(403, "Vérification de titularité échouée.")

    jeton = emettre_jeton_titularite(db, session)
    return {
        "jeton_titularite": jeton,
        "expire_le": session.expire_le.isoformat(),
        "usage": "unique",
    }
