"""Compte : téléphone + OTP (F1.1), consentement, droit à l'effacement (§12.1)."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app import modeles
from app.db import obtenir_session
from app.modeles import Utilisateur
from app.securite import emettre_jeton_session, utilisateur_authentifie, utilisateur_courant
from app.services import dossier, otp
from app.services.plans import plan_effectif

routeur = APIRouter(prefix="/comptes", tags=["comptes"])


class DemandeOTP(BaseModel):
    telephone: str


class VerificationOTP(BaseModel):
    telephone: str
    code: str
    # Consentement éclairé aux trois lois (écran « Le pacte ») — obligatoire à
    # la création du compte, horodaté et conservé comme preuve.
    consentement: bool = False


class MiseAJourCompte(BaseModel):
    declarations: dict | None = None


def _profil(db: Session, utilisateur: Utilisateur) -> dict:
    return {
        "id": utilisateur.id,
        "telephone": utilisateur.telephone,
        "plan": utilisateur.plan,
        "plan_effectif": plan_effectif(db, utilisateur),
        "mode_actuel": utilisateur.mode_actuel,
        "declarations": utilisateur.declarations or {},
        "frequence_veille": utilisateur.frequence_veille,
    }


@routeur.post("/otp/demander", status_code=204)
def demander_otp(demande: DemandeOTP, db: Session = Depends(obtenir_session)) -> None:
    otp.demander_code(db, demande.telephone)


@routeur.post("/otp/verifier")
def verifier_otp(demande: VerificationOTP, db: Session = Depends(obtenir_session)) -> dict:
    otp.verifier_code(db, demande.telephone, demande.code)

    utilisateur = db.scalar(
        select(Utilisateur).where(Utilisateur.telephone == demande.telephone)
    )
    if utilisateur is None:
        if not demande.consentement:
            raise HTTPException(
                400, "Le consentement aux trois lois est requis pour créer le compte."
            )
        utilisateur = Utilisateur(
            telephone=demande.telephone, consentement_horodate=datetime.now(UTC)
        )
        db.add(utilisateur)
        db.flush()

    return {"jeton": emettre_jeton_session(utilisateur.id), "utilisateur": _profil(db, utilisateur)}


@routeur.get("/moi")
def moi(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    return _profil(db, utilisateur)


@routeur.patch("/moi")
def mettre_a_jour(
    demande: MiseAJourCompte,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    if demande.declarations is not None:
        utilisateur.declarations = {
            **(utilisateur.declarations or {}),
            **demande.declarations,
        }
        db.flush()
    return _profil(db, utilisateur)


@routeur.delete("/moi", status_code=204)
def effacer_compte(
    utilisateur: Utilisateur = Depends(utilisateur_authentifie),
    db: Session = Depends(obtenir_session),
) -> None:
    """Droit à l'effacement (§12.1) : purge complète et immédiate,
    ouverte aussi aux comptes suspendus."""
    # Fichiers d'abord : si une suppression échoue, l'erreur annule la purge en
    # base et la demande reste rejouable, au lieu de laisser un fichier orphelin.
    dossier.supprimer_fichiers(db, utilisateur)
    # Ordre : enfants avant parents (contraintes de clés étrangères).
    tables_filles = [
        (modeles.DemandeRetrait, modeles.DemandeRetrait.utilisateur_id),
        (modeles.Correspondance, modeles.Correspondance.utilisateur_id),
        (modeles.Scan, modeles.Scan.utilisateur_id),
        (modeles.SessionVerification, modeles.SessionVerification.utilisateur_id),
        (modeles.GabaritBiometrique, modeles.GabaritBiometrique.utilisateur_id),
        (modeles.DossierPreuve, modeles.DossierPreuve.utilisateur_id),
        (modeles.ScoreVulnerabilite, modeles.ScoreVulnerabilite.utilisateur_id),
        (modeles.QueteUtilisateur, modeles.QueteUtilisateur.utilisateur_id),
        (modeles.Abonnement, modeles.Abonnement.utilisateur_id),
        (modeles.EmpreinteNCII, modeles.EmpreinteNCII.utilisateur_id),
        (modeles.IdentiteVeille, modeles.IdentiteVeille.utilisateur_id),
        (modeles.Alerte, modeles.Alerte.utilisateur_id),
    ]
    for table, colonne in tables_filles:
        db.execute(delete(table).where(colonne == utilisateur.id))
    db.execute(
        delete(modeles.Parrainage).where(
            (modeles.Parrainage.parrain_id == utilisateur.id)
            | (modeles.Parrainage.filleul_id == utilisateur.id)
        )
    )
    db.execute(
        delete(modeles.CodeOTP).where(modeles.CodeOTP.telephone == utilisateur.telephone)
    )
    # Les membres de la famille gardent leur compte, sans lien vers le compte effacé.
    db.execute(
        update(Utilisateur)
        .where(Utilisateur.famille_proprietaire_id == utilisateur.id)
        .values(famille_proprietaire_id=None)
    )
    db.execute(delete(Utilisateur).where(Utilisateur.id == utilisateur.id))
