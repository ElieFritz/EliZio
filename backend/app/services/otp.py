"""Création de compte par téléphone + OTP (F1.1). Pas d'email obligatoire."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta
from typing import ClassVar

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import parametres
from app.modeles import CodeOTP
from app.securite import hacher


class FournisseurSMS:
    def envoyer(self, telephone: str, message: str) -> None:  # pragma: no cover
        raise NotImplementedError


class SMSConsole(FournisseurSMS):
    """Fournisseur de dev : journalise le code au lieu de l'envoyer.
    En production : passerelle SMS locale (à intégrer avec ses identifiants)."""

    derniers_envois: ClassVar[dict[str, str]] = {}

    def envoyer(self, telephone: str, message: str) -> None:
        SMSConsole.derniers_envois[telephone] = message
        print(f"[SMS -> {telephone}] {message}")


def fournisseur_sms() -> FournisseurSMS:
    return SMSConsole()


def demander_code(db: Session, telephone: str) -> None:
    recent = db.scalar(
        select(CodeOTP)
        .where(CodeOTP.telephone == telephone, CodeOTP.utilise.is_(False))
        .order_by(CodeOTP.cree_le.desc())
    )
    if recent is not None:
        cree_le = recent.cree_le if recent.cree_le.tzinfo else recent.cree_le.replace(tzinfo=UTC)
        if cree_le > datetime.now(UTC) - timedelta(seconds=60):
            raise HTTPException(429, "Un code vient d'être envoyé — réessayer dans une minute.")

    code = f"{secrets.randbelow(1_000_000):06d}"
    db.add(
        CodeOTP(
            telephone=telephone,
            code_hache=hacher(code),
            expire_le=datetime.now(UTC) + timedelta(minutes=parametres.otp_duree_minutes),
        )
    )
    db.flush()
    fournisseur_sms().envoyer(telephone, f"Code liZio : {code}")


def verifier_code(db: Session, telephone: str, code: str) -> None:
    entree = db.scalar(
        select(CodeOTP)
        .where(CodeOTP.telephone == telephone, CodeOTP.utilise.is_(False))
        .order_by(CodeOTP.cree_le.desc())
    )
    if entree is None:
        raise HTTPException(400, "Aucun code en attente pour ce numéro.")
    expire_le = entree.expire_le if entree.expire_le.tzinfo else entree.expire_le.replace(tzinfo=UTC)
    if expire_le < datetime.now(UTC):
        raise HTTPException(400, "Code expiré — en demander un nouveau.")
    if entree.essais >= parametres.otp_essais_max:
        raise HTTPException(429, "Trop de tentatives — demander un nouveau code.")
    entree.essais += 1
    if entree.code_hache != hacher(code):
        # Commit immédiat : le compteur d'essais doit survivre au rollback
        # déclenché par l'erreur HTTP (sinon la limitation de débit est inopérante).
        db.commit()
        raise HTTPException(400, "Code incorrect.")
    entree.utilise = True
    db.flush()
