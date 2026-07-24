"""Mode Urgence (F1.7). Gratuit, sans condition, à vie — aucun quota ici."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import obtenir_session
from app.modeles import Utilisateur
from app.securite import utilisateur_courant
from app.services import urgence

routeur = APIRouter(prefix="/urgence", tags=["urgence"])


@routeur.post("/activer")
def activer(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    urgence.basculer_en_urgence(db, utilisateur)
    return {"mode_actuel": utilisateur.mode_actuel, "protocole": urgence.PROTOCOLE}


@routeur.post("/terminer")
def terminer(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    """Bouton « Je vais mieux » — restaure le Mode Veille."""
    urgence.revenir_en_veille(db, utilisateur)
    return {"mode_actuel": utilisateur.mode_actuel}


@routeur.get("/protocole")
def protocole(utilisateur: Utilisateur = Depends(utilisateur_courant)) -> list[dict]:
    return urgence.PROTOCOLE
