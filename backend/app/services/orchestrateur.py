"""Orchestrateur de recherche (F1.4–F1.6, §10.3).

Interroge les moteurs, dédoublonne (URL normalisée puis domaine), compare aux
scans précédents (détection de nouveauté), qualifie chaque nouveauté et bascule
en Mode Urgence si un résultat critique apparaît.

L'image reçue vient du flux liveness (jeton de titularité consommé en amont).
Elle reste en mémoire le temps de l'appel et n'est jamais persistée.
"""

from __future__ import annotations

from datetime import UTC, datetime
from urllib.parse import urlsplit

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import parametres
from app.modeles import Correspondance, Scan, Utilisateur
from app.moteurs import MoteurRechercheInverse, ResultatBrut, construire_moteurs
from app.services import alertes, score, urgence
from app.services.qualification import EntreeQualification, construire_agent


def normaliser_url(url: str) -> str:
    brut = url.strip()
    if "://" not in brut:
        brut = "https://" + brut
    morceaux = urlsplit(brut.lower())
    return f"{morceaux.netloc.removeprefix('www.')}{morceaux.path.rstrip('/')}"


def domaine_de(url: str) -> str:
    return normaliser_url(url).split("/", 1)[0]


def executer_scan(
    db: Session,
    utilisateur: Utilisateur,
    image: bytes,
    *,
    type_scan: str = "manuel",
    session_verification_id: str | None = None,
    moteurs: list[MoteurRechercheInverse] | None = None,
) -> Scan:
    moteurs = moteurs if moteurs is not None else construire_moteurs(
        parametres.moteurs_recherche
    )
    agent = construire_agent()

    scan = Scan(
        utilisateur_id=utilisateur.id,
        session_verification_id=session_verification_id,
        type=type_scan,
        statut="en_cours",
    )
    db.add(scan)
    db.flush()

    bruts: list[ResultatBrut] = []
    sources: list[str] = []
    for moteur in moteurs:
        try:
            bruts.extend(moteur.rechercher(image))
            sources.append(moteur.nom)
        except Exception:  # noqa: BLE001 — un moteur en panne n'arrête pas le scan
            sources.append(f"{moteur.nom}:echec")

    # Dédoublonnage : URL normalisée d'abord, puis un seul résultat par domaine
    # pour les entrées sans chemin distinctif.
    vus: set[str] = set()
    dedupliques: list[ResultatBrut] = []
    for brut in bruts:
        cle = normaliser_url(brut.url)
        if cle in vus:
            continue
        vus.add(cle)
        dedupliques.append(brut)

    existantes = {
        normaliser_url(c.url_source): c
        for c in db.scalars(
            select(Correspondance).where(Correspondance.utilisateur_id == utilisateur.id)
        )
    }

    critique_detecte = False
    gravite_max = None
    for brut in dedupliques:
        cle = normaliser_url(brut.url)
        if cle in existantes:
            existantes[cle].derniere_vue = datetime.now(UTC)
            continue
        sortie = agent.qualifier(
            EntreeQualification(
                domaine=domaine_de(brut.url), titre=brut.titre, similarite=brut.score
            )
        )
        db.add(
            Correspondance(
                scan_id=scan.id,
                utilisateur_id=utilisateur.id,
                url_source=brut.url,
                domaine=domaine_de(brut.url),
                similarite=brut.score,
                gravite=sortie.gravite,
                type=sortie.type,
                confiance=sortie.confiance,
                justification=sortie.justification,
            )
        )
        if sortie.gravite == "critique":
            critique_detecte = True
        if gravite_max is None or _rang(sortie.gravite) > _rang(gravite_max):
            gravite_max = sortie.gravite

    scan.statut = "termine"
    scan.sources_interrogees = sources
    scan.termine_le = datetime.now(UTC)
    db.flush()

    if critique_detecte:
        # Bascule automatique : on ne met jamais en scène la découverte d'un drame.
        urgence.basculer_en_urgence(db, utilisateur)
    elif gravite_max is not None and type_scan == "veille":
        alertes.notifier(db, utilisateur, gravite_max)

    score.calculer_score(db, utilisateur)
    return scan


def _rang(gravite: str) -> int:
    return ["benin", "surveiller", "preoccupant", "critique"].index(gravite)
