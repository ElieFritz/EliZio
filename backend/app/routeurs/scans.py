"""Scan (F1.4), résultats (F1.5), actions sur correspondances et retraits (F2.3).

POST /scans est la SEULE route de toute l'API qui accepte une image, et elle
exige un jeton de titularité valide (Loi 1). L'image est lue en mémoire,
transmise aux moteurs, puis oubliée — jamais persistée (§11).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import obtenir_session
from app.modeles import Correspondance, DemandeRetrait, Scan, Utilisateur
from app.securite import consommer_jeton_titularite, utilisateur_courant
from app.services import orchestrateur, plans, retrait

routeur = APIRouter(tags=["scans"])


class ActionCorrespondance(BaseModel):
    statut: str  # surveille | ignore


class DemandeSignalement(BaseModel):
    plateforme: str


class ChangementStatutRetrait(BaseModel):
    statut: str


def _correspondance_publique(c: Correspondance) -> dict:
    return {
        "id": c.id,
        "url_source": c.url_source,
        "domaine": c.domaine,
        "similarite": c.similarite,
        "gravite": c.gravite,
        "type": c.type,
        "justification": c.justification,
        "statut": c.statut,
        "premiere_detection": c.premiere_detection.isoformat(),
        "derniere_vue": c.derniere_vue.isoformat(),
        # Aperçu flouté par défaut : l'app charge l'aperçu depuis la source
        # d'origine à la demande — jamais mis en cache côté serveur (§11).
        "apercu_floute": True,
    }


@routeur.post("/scans", status_code=201)
def lancer_scan(
    image_live: UploadFile = File(..., description="Capture issue du flux liveness"),
    x_jeton_titularite: str = Header(..., alias="X-Jeton-Titularite"),
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    session_verification = consommer_jeton_titularite(db, utilisateur, x_jeton_titularite)
    plans.verifier_quota_scan(db, utilisateur)

    image = image_live.file.read()
    scan = orchestrateur.executer_scan(
        db,
        utilisateur,
        image,
        session_verification_id=session_verification.id,
    )
    del image  # l'image ne survit pas à la requête

    correspondances = db.scalars(
        select(Correspondance).where(Correspondance.scan_id == scan.id)
    ).all()
    return {
        "scan": {
            "id": scan.id,
            "statut": scan.statut,
            "sources_interrogees": scan.sources_interrogees,
        },
        "correspondances": [_correspondance_publique(c) for c in correspondances],
        # L'app bascule directement en Mode Urgence sans séquence de révélation
        # si un résultat critique est présent (§4.2, règle absolue).
        "mode_actuel": utilisateur.mode_actuel,
    }


@routeur.get("/scans")
def lister_scans(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> list[dict]:
    scans = db.scalars(
        select(Scan)
        .where(Scan.utilisateur_id == utilisateur.id)
        .order_by(Scan.demarre_le.desc())
    ).all()
    return [
        {
            "id": s.id,
            "type": s.type,
            "statut": s.statut,
            "demarre_le": s.demarre_le.isoformat(),
            "sources_interrogees": s.sources_interrogees,
        }
        for s in scans
    ]


@routeur.get("/correspondances")
def lister_correspondances(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> list[dict]:
    correspondances = db.scalars(
        select(Correspondance)
        .where(Correspondance.utilisateur_id == utilisateur.id)
        .order_by(Correspondance.premiere_detection.desc())
    ).all()
    return [_correspondance_publique(c) for c in correspondances]


@routeur.patch("/correspondances/{correspondance_id}")
def agir_sur_correspondance(
    correspondance_id: str,
    action: ActionCorrespondance,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    if action.statut not in ("surveille", "ignore"):
        raise HTTPException(400, "Statut autorisé : surveille ou ignore")
    correspondance = db.get(Correspondance, correspondance_id)
    if correspondance is None or correspondance.utilisateur_id != utilisateur.id:
        raise HTTPException(404, "Correspondance introuvable")
    correspondance.statut = action.statut
    db.flush()
    from app.services import score

    score.calculer_score(db, utilisateur)
    return _correspondance_publique(correspondance)


@routeur.post("/correspondances/{correspondance_id}/retraits", status_code=201)
def signaler(
    correspondance_id: str,
    demande: DemandeSignalement,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    correspondance = db.get(Correspondance, correspondance_id)
    if correspondance is None or correspondance.utilisateur_id != utilisateur.id:
        raise HTTPException(404, "Correspondance introuvable")
    plans.verifier_quota_retrait(db, utilisateur)
    demande_retrait = retrait.creer_demande(db, utilisateur, correspondance, demande.plateforme)
    return {
        "id": demande_retrait.id,
        "plateforme": demande_retrait.plateforme,
        "canal": demande_retrait.canal,
        "texte_signalement": demande_retrait.texte_signalement,
        "statut": demande_retrait.statut,
    }


@routeur.get("/retraits")
def lister_retraits(
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> list[dict]:
    demandes = db.scalars(
        select(DemandeRetrait)
        .where(DemandeRetrait.utilisateur_id == utilisateur.id)
        .order_by(DemandeRetrait.envoye_le.desc())
    ).all()
    return [
        {
            "id": d.id,
            "correspondance_id": d.correspondance_id,
            "plateforme": d.plateforme,
            "statut": d.statut,
            "envoye_le": d.envoye_le.isoformat(),
            "relances": d.relances,
        }
        for d in demandes
    ]


@routeur.patch("/retraits/{retrait_id}")
def suivre_retrait(
    retrait_id: str,
    changement: ChangementStatutRetrait,
    utilisateur: Utilisateur = Depends(utilisateur_courant),
    db: Session = Depends(obtenir_session),
) -> dict:
    demande = db.get(DemandeRetrait, retrait_id)
    if demande is None or demande.utilisateur_id != utilisateur.id:
        raise HTTPException(404, "Demande introuvable")
    demande = retrait.changer_statut(db, demande, changement.statut)
    if changement.statut == "retire":
        from app.services import score

        score.calculer_score(db, utilisateur)
    return {"id": demande.id, "statut": demande.statut, "resolu_le": (
        demande.resolu_le.isoformat() if demande.resolu_le else None
    )}


@routeur.get("/retraits/plateformes")
def plateformes_disponibles() -> list[dict]:
    return [
        {"code": code, "canal": modele["canal"]}
        for code, modele in retrait.MODELES_SIGNALEMENT.items()
    ]
