"""Veille continue (F2.1) et veille par nom/pseudonyme (F2.7).

Contrainte structurante : aucune image n'étant stockée côté serveur (§11), la
veille programmée ne peut PAS relancer une recherche par visage — celle-ci
exige une capture live et un jeton de titularité. La veille automatique couvre
donc : (1) la re-vérification des correspondances connues, (2) la recherche par
nom et pseudonyme sur les sources publiques. La recherche par visage reste un
acte volontaire de l'utilisateur, ce qui est cohérent avec la Loi 1.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import ClassVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles import Correspondance, IdentiteVeille, Scan, Utilisateur
from app.services import alertes, score
from app.services.qualification import EntreeQualification, construire_agent


class MoteurVeilleNom:
    """Interface de recherche par nom sur sources publiques."""

    def rechercher(self, terme: str) -> list[dict]:  # [{url, titre}]
        raise NotImplementedError


class VeilleNomSimulee(MoteurVeilleNom):
    resultats: ClassVar[dict[str, list[dict]]] = {}

    def rechercher(self, terme: str) -> list[dict]:
        return list(VeilleNomSimulee.resultats.get(terme, []))


def executer_veille_utilisateur(
    db: Session, utilisateur: Utilisateur, moteur_nom: MoteurVeilleNom | None = None
) -> Scan:
    from app.services.orchestrateur import domaine_de, normaliser_url

    moteur_nom = moteur_nom or VeilleNomSimulee()
    agent = construire_agent()

    scan = Scan(utilisateur_id=utilisateur.id, type="veille", statut="en_cours")
    db.add(scan)
    db.flush()

    existantes = {
        normaliser_url(c.url_source): c
        for c in db.scalars(
            select(Correspondance).where(Correspondance.utilisateur_id == utilisateur.id)
        )
    }

    identites = db.scalars(
        select(IdentiteVeille).where(IdentiteVeille.utilisateur_id == utilisateur.id)
    ).all()

    gravite_max: str | None = None
    for identite in identites:
        for resultat in moteur_nom.rechercher(identite.valeur):
            cle = normaliser_url(resultat["url"])
            if cle in existantes:
                deja_connue = existantes[cle]
                if deja_connue is not None:
                    deja_connue.derniere_vue = datetime.now(UTC)
                continue
            sortie = agent.qualifier(
                EntreeQualification(
                    domaine=domaine_de(resultat["url"]), titre=resultat.get("titre")
                )
            )
            db.add(
                Correspondance(
                    scan_id=scan.id,
                    utilisateur_id=utilisateur.id,
                    url_source=resultat["url"],
                    domaine=domaine_de(resultat["url"]),
                    gravite=sortie.gravite,
                    type=sortie.type,
                    confiance=sortie.confiance,
                    justification=sortie.justification,
                )
            )
            existantes[cle] = None  # type: ignore[assignment]
            if gravite_max is None or _rang(sortie.gravite) > _rang(gravite_max):
                gravite_max = sortie.gravite

    scan.statut = "termine"
    scan.sources_interrogees = ["veille_nom"]
    scan.termine_le = datetime.now(UTC)
    db.flush()

    if gravite_max == "critique":
        from app.services import urgence

        urgence.basculer_en_urgence(db, utilisateur)
    elif gravite_max is not None:
        alertes.notifier(db, utilisateur, gravite_max)

    score.calculer_score(db, utilisateur)
    return scan


def executer_veilles_dues(db: Session) -> int:
    """Point d'entrée du worker planifié (ARQ/Celery en production)."""
    maintenant = datetime.now(UTC)
    utilisateurs = db.scalars(
        select(Utilisateur).where(Utilisateur.frequence_veille.is_not(None))
    ).all()
    executees = 0
    for utilisateur in utilisateurs:
        periode = timedelta(days=1 if utilisateur.frequence_veille == "quotidienne" else 7)
        dernier = db.scalar(
            select(Scan)
            .where(Scan.utilisateur_id == utilisateur.id, Scan.type == "veille")
            .order_by(Scan.demarre_le.desc())
        )
        if dernier is not None:
            demarre = (
                dernier.demarre_le
                if dernier.demarre_le.tzinfo
                else dernier.demarre_le.replace(tzinfo=UTC)
            )
            if demarre > maintenant - periode:
                continue
        executer_veille_utilisateur(db, utilisateur)
        executees += 1
    return executees


def _rang(gravite: str) -> int:
    return ["benin", "surveiller", "preoccupant", "critique"].index(gravite)
