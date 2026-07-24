"""Score (F1.9), quêtes (F2.5), veille (F2.1/F2.7), NCII (F2.4), alertes (F2.2)."""

from __future__ import annotations

import re
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db import obtenir_session
from app.modeles import Alerte, EmpreinteNCII, IdentiteVeille, ScoreVulnerabilite, Utilisateur
from app.securite import utilisateur_courant
from app.services import plans, quetes, score

routeur = APIRouter(tags=["protection"])


class ConfigurationVeille(BaseModel):
    frequence: str | None  # hebdomadaire | quotidienne | None (désactivée)


class NouvelleIdentite(BaseModel):
    valeur: str
    type: str = "pseudonyme"


class NouvelleEmpreinte(BaseModel):
    # Empreinte calculée sur l'appareil — l'image ne transite jamais (F2.4).
    empreinte: str
    algo: str = "pdq"
    consentement: bool


@routeur.get("/score")
def obtenir_score(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    dernier = db.scalar(
        select(ScoreVulnerabilite)
        .where(ScoreVulnerabilite.utilisateur_id == utilisateur.id)
        .order_by(ScoreVulnerabilite.calcule_le.desc())
    )
    if dernier is None:
        dernier = score.calculer_score(db, utilisateur)
    return {
        "valeur": dernier.valeur,
        "statut": score.statut(dernier.valeur),
        "composantes": dernier.composantes,
        "actions": score.actions_recommandees(dernier.composantes),
    }


@routeur.get("/quetes")
def lister_quetes(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> list[dict]:
    return quetes.etat_quetes(db, utilisateur)


@routeur.post("/quetes/{code}/completer")
def completer(
    code: str,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    return quetes.completer_quete(db, utilisateur, code)


@routeur.put("/veille")
def configurer_veille(
    configuration: ConfigurationVeille,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    if configuration.frequence is not None:
        if configuration.frequence not in ("hebdomadaire", "quotidienne"):
            raise HTTPException(400, "Fréquence : hebdomadaire ou quotidienne")
        plans.verifier_frequence_veille(db, utilisateur, configuration.frequence)
    utilisateur.frequence_veille = configuration.frequence
    db.flush()
    score.calculer_score(db, utilisateur)
    return {"frequence_veille": utilisateur.frequence_veille}


@routeur.get("/veille/identites")
def lister_identites(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> list[dict]:
    identites = db.scalars(
        select(IdentiteVeille).where(IdentiteVeille.utilisateur_id == utilisateur.id)
    ).all()
    return [{"id": i.id, "valeur": i.valeur, "type": i.type} for i in identites]


@routeur.post("/veille/identites", status_code=201)
def ajouter_identite(
    demande: NouvelleIdentite,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    if demande.type not in ("nom", "pseudonyme"):
        raise HTTPException(400, "Type : nom ou pseudonyme")
    identite = IdentiteVeille(
        utilisateur_id=utilisateur.id, valeur=demande.valeur, type=demande.type
    )
    db.add(identite)
    db.flush()
    return {"id": identite.id, "valeur": identite.valeur, "type": identite.type}


@routeur.delete("/veille/identites/{identite_id}", status_code=204)
def retirer_identite(
    identite_id: str,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> None:
    db.execute(
        delete(IdentiteVeille).where(
            IdentiteVeille.id == identite_id,
            IdentiteVeille.utilisateur_id == utilisateur.id,
        )
    )


@routeur.post("/ncii/empreintes", status_code=201)
def deposer_empreinte(
    demande: NouvelleEmpreinte,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    if not demande.consentement:
        raise HTTPException(400, "Le consentement explicite est requis (étape 3 du protocole).")
    if not re.fullmatch(r"[0-9a-fA-F]{32,128}", demande.empreinte):
        raise HTTPException(
            400, "Empreinte invalide : hexadécimal attendu — jamais une image."
        )
    empreinte = EmpreinteNCII(
        utilisateur_id=utilisateur.id, empreinte=demande.empreinte, algo=demande.algo
    )
    # TODO V1 : transmission au partenaire hash NCII (StopNCII ou équivalent),
    # conditions d'intégration à contractualiser (§17.3).
    db.add(empreinte)
    db.flush()
    return {"id": empreinte.id, "algo": empreinte.algo, "statut": "enregistree"}


@routeur.get("/alertes")
def lister_alertes(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> list[dict]:
    alertes = db.scalars(
        select(Alerte)
        .where(Alerte.utilisateur_id == utilisateur.id)
        .order_by(Alerte.envoyee_le.desc())
    ).all()
    return [
        {
            "id": a.id,
            "gravite": a.gravite,
            "titre": a.titre,
            "corps": a.corps,
            "envoyee_le": a.envoyee_le.isoformat(),
            "traitee": a.traitee_le is not None,
        }
        for a in alertes
    ]


@routeur.post("/alertes/{alerte_id}/traiter")
def traiter_alerte(
    alerte_id: str,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    alerte = db.get(Alerte, alerte_id)
    if alerte is None or alerte.utilisateur_id != utilisateur.id:
        raise HTTPException(404, "Alerte introuvable")
    alerte.traitee_le = datetime.now(UTC)
    db.flush()
    score.calculer_score(db, utilisateur)
    return {"id": alerte.id, "traitee": True}
