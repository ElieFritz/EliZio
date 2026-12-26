"""Paiement (F1.10, §9.3) : MTN MoMo et Orange Money en priorité, carte en
complément, via agrégateur (CinetPay / Notch Pay).

Les échecs de paiement mobile money sont fréquents : relance et conservation de
l'accès pendant 72 h de grâce.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import parametres
from app.modeles import Abonnement, Utilisateur
from app.services.plans import PLANS

MOYENS = ("mtn_momo", "orange_money", "carte")


class FournisseurPaiement:
    def initier(self, utilisateur: Utilisateur, plan: str, moyen: str) -> dict:
        raise NotImplementedError


class SimulateurPaiement(FournisseurPaiement):
    """Dev : accepte immédiatement. Le webhook confirme comme en production."""

    def initier(self, utilisateur: Utilisateur, plan: str, moyen: str) -> dict:
        return {"reference": f"sim_{secrets.token_hex(8)}", "url_paiement": None}


class CinetPayPaiement(FournisseurPaiement):  # pragma: no cover — nécessite des clés
    """Adaptateur agrégateur — endpoints et signature à valider contre la
    documentation CinetPay au moment de contractualiser."""

    def initier(self, utilisateur: Utilisateur, plan: str, moyen: str) -> dict:
        raise RuntimeError("Adaptateur CinetPay non configuré (clés manquantes)")


def fournisseur() -> FournisseurPaiement:
    if parametres.fournisseur_paiement == "cinetpay":
        return CinetPayPaiement()
    return SimulateurPaiement()


def souscrire(db: Session, utilisateur: Utilisateur, plan: str, moyen: str) -> Abonnement:
    if plan not in PLANS or plan == "gratuit":
        raise HTTPException(400, "Plan invalide")
    if moyen not in MOYENS:
        raise HTTPException(400, "Moyen de paiement invalide")

    initiation = fournisseur().initier(utilisateur, plan, moyen)
    abonnement = Abonnement(
        utilisateur_id=utilisateur.id,
        plan=plan,
        moyen_paiement=moyen,
        reference_paiement=initiation["reference"],
        transactions=[{"reference": initiation["reference"], "statut": "initie"}],
    )
    db.add(abonnement)
    db.flush()
    return abonnement


def signature_valide(corps: bytes, signature: str) -> bool:
    """HMAC-SHA256 hexadécimal du corps brut. Format à aligner sur la documentation
    de l'agrégateur au moment de contractualiser. Sans secret, tout est refusé."""
    secret = parametres.secret_webhook_paiement
    if not secret:
        return False
    attendue = hmac.new(secret.encode(), corps, hashlib.sha256).hexdigest()
    return hmac.compare_digest(attendue.encode(), signature.encode())


def traiter_webhook(db: Session, reference: str, statut: str) -> Abonnement:
    abonnement = db.scalar(
        select(Abonnement).where(Abonnement.reference_paiement == reference)
    )
    if abonnement is None:
        raise HTTPException(404, "Référence de paiement inconnue")
    utilisateur = db.get(Utilisateur, abonnement.utilisateur_id)

    transactions = list(abonnement.transactions or [])
    if any(t["reference"] == reference and t["statut"] == "succes" for t in transactions):
        # Référence déjà encaissée : une notification rejouée ne prolonge rien.
        return abonnement
    transactions.append({"reference": reference, "statut": statut})
    abonnement.transactions = transactions

    if statut == "succes":
        abonnement.statut = "actif"
        abonnement.periode_fin = datetime.now(UTC) + timedelta(days=30)
        abonnement.grace_jusqua = None
        if utilisateur is not None:
            utilisateur.plan = abonnement.plan
    elif statut == "echec":
        # Échec fréquent en mobile money : 72 h de grâce, l'accès est conservé,
        # une relance automatique est déclenchée par le worker.
        abonnement.statut = "echec"
        abonnement.grace_jusqua = datetime.now(UTC) + timedelta(hours=72)
    db.flush()
    return abonnement


def _fin_acces(abonnement: Abonnement) -> datetime | None:
    fin = abonnement.grace_jusqua or abonnement.periode_fin
    return fin.replace(tzinfo=UTC) if fin is not None and fin.tzinfo is None else fin


def _plan_encore_paye(db: Session, utilisateur: Utilisateur, maintenant: datetime) -> str:
    """Plan du dernier abonnement payé encore en cours, sinon « gratuit »."""
    en_cours = [
        (fin, abonnement.plan)
        for abonnement in db.scalars(
            select(Abonnement).where(
                Abonnement.utilisateur_id == utilisateur.id, Abonnement.statut == "actif"
            )
        )
        if (fin := _fin_acces(abonnement)) is not None and fin >= maintenant
    ]
    return max(en_cours)[1] if en_cours else "gratuit"


def appliquer_expirations(db: Session) -> int:
    """Worker : rétrograde au plan gratuit les abonnements expirés hors grâce,
    sauf si un autre abonnement payé (renouvellement) est encore en cours."""
    maintenant = datetime.now(UTC)
    retrogrades = 0
    abonnements = db.scalars(
        select(Abonnement).where(Abonnement.statut.in_(["actif", "echec"]))
    ).all()
    for abonnement in abonnements:
        fin = _fin_acces(abonnement)
        if fin is None:
            continue
        if fin < maintenant:
            abonnement.statut = "resilie"
            utilisateur = db.get(Utilisateur, abonnement.utilisateur_id)
            if utilisateur is not None and utilisateur.plan == abonnement.plan:
                utilisateur.plan = _plan_encore_paye(db, utilisateur, maintenant)
                frequences = PLANS[utilisateur.plan]["frequences_veille"]
                if utilisateur.frequence_veille not in frequences:
                    # Garder une veille si le plan restant en inclut une.
                    utilisateur.frequence_veille = (
                        frequences[0] if utilisateur.frequence_veille and frequences else None
                    )
                if utilisateur.plan != abonnement.plan:
                    retrogrades += 1
    db.flush()
    return retrogrades
