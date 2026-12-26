"""Score de vulnérabilité 0–100 (F1.9, §7.1).

Le score baisse quand une menace est détectée, remonte quand elle est traitée.
Chaque point perdu est associé à une action concrète pour le récupérer.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles import Alerte, Correspondance, Scan, ScoreVulnerabilite, Utilisateur

POIDS_GRAVITE = {"benin": 1, "surveiller": 3, "preoccupant": 6, "critique": 12}
STATUTS_ACTIFS = ("nouveau", "surveille", "signale")


def _composante_exposition(db: Session, utilisateur: Utilisateur) -> float:
    correspondances = db.scalars(
        select(Correspondance).where(
            Correspondance.utilisateur_id == utilisateur.id,
            Correspondance.statut.in_(STATUTS_ACTIFS),
        )
    ).all()
    charge = sum(POIDS_GRAVITE[c.gravite] for c in correspondances)
    return 35.0 * max(0.0, 1.0 - charge / 24.0)


def _composante_reactivite(db: Session, utilisateur: Utilisateur) -> float:
    alertes = db.scalars(
        select(Alerte).where(Alerte.utilisateur_id == utilisateur.id)
    ).all()
    if not alertes:
        return 10.0
    en_retard = [
        a
        for a in alertes
        if a.traitee_le is None
        and (a.envoyee_le if a.envoyee_le.tzinfo else a.envoyee_le.replace(tzinfo=UTC))
        < datetime.now(UTC) - timedelta(days=7)
    ]
    return 10.0 * max(0.0, 1.0 - len(en_retard) / max(len(alertes), 1))


def _composante_couverture(db: Session, utilisateur: Utilisateur) -> float:
    if utilisateur.frequence_veille == "quotidienne":
        return 10.0
    if utilisateur.frequence_veille == "hebdomadaire":
        return 8.0
    dernier_scan = db.scalar(
        select(Scan)
        .where(Scan.utilisateur_id == utilisateur.id, Scan.statut != "echec")
        .order_by(Scan.demarre_le.desc())
    )
    if dernier_scan is not None:
        demarre = (
            dernier_scan.demarre_le
            if dernier_scan.demarre_le.tzinfo
            else dernier_scan.demarre_le.replace(tzinfo=UTC)
        )
        if demarre > datetime.now(UTC) - timedelta(days=30):
            return 4.0
    return 0.0


def calculer_score(db: Session, utilisateur: Utilisateur) -> ScoreVulnerabilite:
    declarations = utilisateur.declarations or {}
    composantes = {
        "exposition": round(_composante_exposition(db, utilisateur), 1),
        "verrouillage_comptes": 25.0 if declarations.get("comptes_prives") else 0.0,
        "hygiene_authentification": 20.0 if declarations.get("deux_fa") else 0.0,
        "reactivite": round(_composante_reactivite(db, utilisateur), 1),
        "couverture_veille": _composante_couverture(db, utilisateur),
    }
    score = ScoreVulnerabilite(
        utilisateur_id=utilisateur.id,
        valeur=round(sum(composantes.values())),
        composantes=composantes,
    )
    db.add(score)
    db.flush()
    return score


def statut(valeur: int) -> str:
    if valeur < 40:
        return "Exposé"
    if valeur < 70:
        return "Couvert"
    if valeur < 85:
        return "Protégé"
    return "Blindé"


def actions_recommandees(composantes: dict) -> list[str]:
    """Le score est une liste de tâches déguisée : chaque point perdu a son action."""
    actions = []
    if composantes.get("verrouillage_comptes", 0) < 25:
        actions.append("Passer vos profils sociaux en privé (+25 points)")
    if composantes.get("hygiene_authentification", 0) < 20:
        actions.append("Activer la double authentification sur vos comptes clés (+20 points)")
    if composantes.get("couverture_veille", 0) < 8:
        actions.append("Activer la veille continue (+8 à +10 points)")
    if composantes.get("exposition", 35) < 35:
        actions.append("Traiter les correspondances actives (signaler, retirer ou ignorer)")
    if composantes.get("reactivite", 10) < 10:
        actions.append("Traiter les alertes en attente depuis plus de 7 jours")
    return actions
