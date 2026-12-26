"""Abonnements et paiement (F1.10, §9), parrainage et famille (F2.6)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import obtenir_session
from app.modeles import Utilisateur
from app.securite import utilisateur_courant
from app.services import paiement, parrainage
from app.services.plans import PLANS

routeur = APIRouter(tags=["paiements"])


class Souscription(BaseModel):
    plan: str
    moyen_paiement: str  # mtn_momo | orange_money | carte


class NotificationPaiement(BaseModel):
    reference: str
    statut: str  # succes | echec


class CodeParrainage(BaseModel):
    code: str


class MembreFamille(BaseModel):
    telephone: str


@routeur.get("/abonnements/plans")
def lister_plans() -> dict:
    return {
        nom: {"prix_fcfa": details["prix_fcfa"], "frequences_veille": details["frequences_veille"]}
        for nom, details in PLANS.items()
    }


@routeur.post("/abonnements", status_code=201)
def souscrire(
    demande: Souscription,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    abonnement = paiement.souscrire(db, utilisateur, demande.plan, demande.moyen_paiement)
    return {
        "id": abonnement.id,
        "plan": abonnement.plan,
        "statut": abonnement.statut,
        "reference_paiement": abonnement.reference_paiement,
    }


async def verifier_signature_webhook(
    request: Request, x_signature: str = Header("", alias="X-Signature")
) -> None:
    if not paiement.signature_valide(await request.body(), x_signature):
        raise HTTPException(401, "Signature de l'agrégateur invalide")


@routeur.post("/paiements/webhook", dependencies=[Depends(verifier_signature_webhook)])
def webhook_paiement(
    notification: NotificationPaiement, db: Session = Depends(obtenir_session)
) -> dict:
    abonnement = paiement.traiter_webhook(db, notification.reference, notification.statut)
    return {"id": abonnement.id, "statut": abonnement.statut}


@routeur.get("/parrainage")
def mon_code(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    return {"code": parrainage.code_de(db, utilisateur)}


@routeur.post("/parrainage/utiliser")
def utiliser_code(
    demande: CodeParrainage,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    parrainage.utiliser_code(db, utilisateur, demande.code)
    return {"veille_offerte_jusqua": utilisateur.veille_offerte_jusqua.isoformat()}


@routeur.post("/famille/membres", status_code=201)
def ajouter_membre(
    demande: MembreFamille,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    membre = parrainage.ajouter_au_plan_famille(db, utilisateur, demande.telephone)
    return {"id": membre.id, "telephone": membre.telephone}
