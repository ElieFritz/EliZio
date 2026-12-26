"""Jetons de session (JWT), jeton de titularité (usage unique, 5 min) et hachages."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import parametres
from app.db import obtenir_session
from app.modeles import SessionVerification, Utilisateur


def hacher(valeur: str) -> str:
    return hmac.new(
        parametres.secret_jetons.encode(), valeur.encode(), hashlib.sha256
    ).hexdigest()


# ── Session utilisateur (JWT) ────────────────────────────────────────────────


def emettre_jeton_session(utilisateur_id: str) -> str:
    charge = {
        "sub": utilisateur_id,
        "exp": datetime.now(UTC) + timedelta(days=parametres.duree_session_jours),
    }
    return jwt.encode(charge, parametres.secret_jetons, algorithm="HS256")


def utilisateur_authentifie(
    request: Request, db: Session = Depends(obtenir_session)
) -> Utilisateur:
    """Session valide, compte suspendu compris. Réservé à l'effacement et au Mode
    Urgence ; partout ailleurs, utiliser `utilisateur_courant`."""
    entete = request.headers.get("Authorization", "")
    if not entete.startswith("Bearer "):
        raise HTTPException(401, "Jeton de session manquant")
    try:
        charge = jwt.decode(
            entete.removeprefix("Bearer "), parametres.secret_jetons, algorithms=["HS256"]
        )
    except jwt.PyJWTError as erreur:
        raise HTTPException(401, "Jeton de session invalide") from erreur

    utilisateur = db.get(Utilisateur, charge["sub"])
    if utilisateur is None:
        raise HTTPException(401, "Compte introuvable")
    return utilisateur


def utilisateur_courant(
    utilisateur: Utilisateur = Depends(utilisateur_authentifie),
) -> Utilisateur:
    if utilisateur.statut == "suspendu":
        raise HTTPException(403, "Compte suspendu — contacter le support")
    return utilisateur


# ── Jeton de titularité (Loi 1) ──────────────────────────────────────────────


def emettre_jeton_titularite(
    db: Session, session_verification: SessionVerification
) -> str:
    """Jeton signé, valable 5 minutes, à usage unique, lié à la session de vérification."""
    jeton = secrets.token_urlsafe(32)
    session_verification.jeton_hache = hacher(jeton)
    session_verification.jeton_utilise = False
    session_verification.expire_le = datetime.now(UTC) + timedelta(
        minutes=parametres.duree_jeton_titularite_minutes
    )
    db.flush()
    return jeton


def consommer_jeton_titularite(
    db: Session, utilisateur: Utilisateur, jeton: str
) -> SessionVerification:
    """Valide et consomme le jeton. L'API refuse toute recherche sans jeton valide —
    pas de mode dégradé, pas de mode admin."""
    session = db.scalar(
        select(SessionVerification).where(
            SessionVerification.jeton_hache == hacher(jeton),
            SessionVerification.utilisateur_id == utilisateur.id,
        )
    )
    if session is None or session.resultat != "succes":
        raise HTTPException(401, "Jeton de titularité invalide")
    if session.jeton_utilise:
        raise HTTPException(401, "Jeton de titularité déjà utilisé")
    expire_le = session.expire_le
    if expire_le is not None and expire_le.tzinfo is None:
        expire_le = expire_le.replace(tzinfo=UTC)
    if expire_le is None or expire_le < datetime.now(UTC):
        raise HTTPException(401, "Jeton de titularité expiré")
    session.jeton_utilise = True
    db.flush()
    return session
