"""Dossiers de preuve (F1.8). Quota levé en Mode Urgence."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import obtenir_session
from app.modeles import DossierPreuve, Utilisateur
from app.securite import utilisateur_courant
from app.services import dossier, plans

routeur = APIRouter(prefix="/dossiers-preuve", tags=["dossiers"])


class NouveauDossier(BaseModel):
    correspondance_ids: list[str] = Field(min_length=1)


@routeur.post("", status_code=201)
def generer(
    demande: NouveauDossier,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    plans.verifier_quota_dossier(db, utilisateur)
    genere = dossier.generer_dossier(db, utilisateur, demande.correspondance_ids)
    return {
        "id": genere.id,
        "hash_sha256": genere.hash_sha256,
        "horodatage_certifie": genere.horodatage_certifie.isoformat(),
        "correspondances": genere.correspondances,
    }


@routeur.get("")
def lister(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> list[dict]:
    dossiers = db.scalars(
        select(DossierPreuve)
        .where(DossierPreuve.utilisateur_id == utilisateur.id)
        .order_by(DossierPreuve.genere_le.desc())
    ).all()
    return [
        {
            "id": d.id,
            "hash_sha256": d.hash_sha256,
            "horodatage_certifie": d.horodatage_certifie.isoformat(),
            "correspondances": d.correspondances,
        }
        for d in dossiers
    ]
