"""Plans et quotas (cahier des charges §9).

Le paywall porte sur la fréquence de veille et le volume de retraits, jamais
sur la visibilité des résultats. En Mode Urgence, TOUS les quotas sont levés :
aucun écran de paiement ne s'affiche pendant un protocole d'urgence.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeles import DemandeRetrait, DossierPreuve, Scan, Utilisateur

ILLIMITE = None

PLANS: dict[str, dict] = {
    "gratuit": {
        "prix_fcfa": 0,
        "scans_par_mois": 1,
        "dossiers_par_an": 1,
        "retraits_par_mois": 1,
        "frequences_veille": [],
    },
    "essentiel": {
        "prix_fcfa": 2_500,
        "scans_par_mois": 8,
        "dossiers_par_mois": 3,
        "retraits_par_mois": 5,
        "frequences_veille": ["hebdomadaire"],
    },
    "protection": {
        "prix_fcfa": 7_500,
        "scans_par_mois": ILLIMITE,
        "dossiers_par_mois": ILLIMITE,
        "retraits_par_mois": ILLIMITE,
        "frequences_veille": ["hebdomadaire", "quotidienne"],
    },
    "famille": {
        "prix_fcfa": 15_000,
        "scans_par_mois": ILLIMITE,
        "dossiers_par_mois": ILLIMITE,
        "retraits_par_mois": ILLIMITE,
        "frequences_veille": ["hebdomadaire", "quotidienne"],
        "profils": 5,
    },
}


def plan_effectif(db: Session, utilisateur: Utilisateur) -> str:
    """Plan de l'utilisateur, en tenant compte du plan Famille du propriétaire."""
    if utilisateur.famille_proprietaire_id:
        proprietaire = db.get(Utilisateur, utilisateur.famille_proprietaire_id)
        if proprietaire is not None and proprietaire.plan == "famille":
            return "protection"
    return utilisateur.plan


def _mode_urgence(utilisateur: Utilisateur) -> bool:
    return utilisateur.mode_actuel == "urgence"


def _refus(message: str) -> HTTPException:
    # 402 : la limite du plan est atteinte — jamais levé en Mode Urgence.
    return HTTPException(402, message)


def verifier_quota_scan(db: Session, utilisateur: Utilisateur) -> None:
    if _mode_urgence(utilisateur):
        return
    limites = PLANS[plan_effectif(db, utilisateur)]
    limite = limites.get("scans_par_mois")
    if limite is ILLIMITE:
        return
    depuis = datetime.now(UTC) - timedelta(days=30)
    compte = db.scalar(
        select(func.count()).select_from(Scan).where(
            Scan.utilisateur_id == utilisateur.id,
            Scan.type == "manuel",
            # Aucune source n'a répondu : l'utilisateur n'a rien reçu, rien n'est décompté.
            Scan.statut != "echec",
            Scan.demarre_le >= depuis,
        )
    )
    if compte >= limite:
        raise _refus(
            f"Limite de {limite} scan(s) par mois atteinte pour le plan "
            f"{plan_effectif(db, utilisateur)}."
        )


def verifier_quota_dossier(db: Session, utilisateur: Utilisateur) -> None:
    if _mode_urgence(utilisateur):
        return
    limites = PLANS[plan_effectif(db, utilisateur)]
    if "dossiers_par_an" in limites:
        limite, fenetre = limites["dossiers_par_an"], timedelta(days=365)
    else:
        limite, fenetre = limites.get("dossiers_par_mois"), timedelta(days=30)
    if limite is ILLIMITE:
        return
    compte = db.scalar(
        select(func.count()).select_from(DossierPreuve).where(
            DossierPreuve.utilisateur_id == utilisateur.id,
            DossierPreuve.genere_le >= datetime.now(UTC) - fenetre,
        )
    )
    if compte >= limite:
        raise _refus("Limite de dossiers de preuve atteinte pour votre plan.")


def verifier_quota_retrait(db: Session, utilisateur: Utilisateur) -> None:
    if _mode_urgence(utilisateur):
        return
    limite = PLANS[plan_effectif(db, utilisateur)].get("retraits_par_mois")
    if limite is ILLIMITE:
        return
    compte = db.scalar(
        select(func.count()).select_from(DemandeRetrait).where(
            DemandeRetrait.utilisateur_id == utilisateur.id,
            DemandeRetrait.envoye_le >= datetime.now(UTC) - timedelta(days=30),
        )
    )
    if compte >= limite:
        raise _refus("Limite de demandes de retrait atteinte pour votre plan.")


def verifier_frequence_veille(db: Session, utilisateur: Utilisateur, frequence: str) -> None:
    autorisees = PLANS[plan_effectif(db, utilisateur)]["frequences_veille"]
    offert = utilisateur.veille_offerte_jusqua
    if offert is not None and offert.tzinfo is None:
        offert = offert.replace(tzinfo=UTC)
    if offert is not None and offert > datetime.now(UTC):
        autorisees = list(set(autorisees) | {"hebdomadaire"})
    if frequence not in autorisees:
        raise _refus(
            f"La veille {frequence} n'est pas incluse dans le plan "
            f"{plan_effectif(db, utilisateur)}."
        )
