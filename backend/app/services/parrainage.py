"""Parrainage et plan Famille (F2.6, boucle 2 : protéger un proche).

Un utilisateur invite un proche ; les deux reçoivent un mois de veille offerte.
Le plan Famille couvre 5 profils sous plan Protection.
"""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeles import Parrainage, Utilisateur
from app.services.plans import PLANS


def code_de(db: Session, utilisateur: Utilisateur) -> str:
    if not utilisateur.code_parrainage:
        utilisateur.code_parrainage = f"LZ-{secrets.token_hex(3).upper()}"
        db.flush()
    return utilisateur.code_parrainage


def utiliser_code(db: Session, filleul: Utilisateur, code: str) -> None:
    parrain = db.scalar(select(Utilisateur).where(Utilisateur.code_parrainage == code))
    if parrain is None or parrain.id == filleul.id:
        raise HTTPException(400, "Code de parrainage invalide")
    deja = db.scalar(select(Parrainage).where(Parrainage.filleul_id == filleul.id))
    if deja is not None:
        raise HTTPException(409, "Un parrainage a déjà été appliqué à ce compte")

    db.add(Parrainage(parrain_id=parrain.id, filleul_id=filleul.id))
    offert_jusqua = datetime.now(UTC) + timedelta(days=30)
    for beneficiaire in (parrain, filleul):
        actuel = beneficiaire.veille_offerte_jusqua
        if actuel is not None and actuel.tzinfo is None:
            actuel = actuel.replace(tzinfo=UTC)
        beneficiaire.veille_offerte_jusqua = max(actuel or offert_jusqua, offert_jusqua)
    db.flush()


def ajouter_au_plan_famille(
    db: Session, proprietaire: Utilisateur, telephone_membre: str
) -> Utilisateur:
    if proprietaire.plan != "famille":
        raise HTTPException(402, "Le plan Famille est requis pour ajouter des profils")
    membres = db.scalar(
        select(func.count()).select_from(Utilisateur).where(
            Utilisateur.famille_proprietaire_id == proprietaire.id
        )
    )
    if membres >= PLANS["famille"]["profils"] - 1:
        raise HTTPException(409, "Le plan Famille couvre 5 profils au maximum")
    membre = db.scalar(select(Utilisateur).where(Utilisateur.telephone == telephone_membre))
    if membre is None:
        raise HTTPException(404, "Aucun compte liZio avec ce numéro — l'inviter d'abord")
    if membre.famille_proprietaire_id is not None or membre.id == proprietaire.id:
        raise HTTPException(409, "Ce compte fait déjà partie d'une famille")
    membre.famille_proprietaire_id = proprietaire.id
    db.flush()
    return membre
