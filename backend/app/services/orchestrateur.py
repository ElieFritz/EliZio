"""Orchestrateur de recherche (F1.4–F1.6, §10.3).

Interroge les moteurs, dédoublonne (URL normalisée puis domaine), compare aux
scans précédents (détection de nouveauté), qualifie chaque nouveauté et bascule
en Mode Urgence si un résultat critique apparaît.

L'image reçue vient du flux liveness (jeton de titularité consommé en amont).
Elle reste en mémoire le temps de l'appel et n'est jamais persistée.
"""

from __future__ import annotations

from datetime import UTC, datetime
from urllib.parse import SplitResult, parse_qsl, urlencode, urlsplit

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import parametres
from app.modeles import Correspondance, Scan, Utilisateur
from app.moteurs import MoteurRechercheInverse, ResultatBrut, construire_moteurs
from app.services import alertes, score, urgence
from app.services.qualification import EntreeQualification, construire_agent

# Paramètres de suivi : ils ne changent jamais la page désignée.
PARAMETRES_SUIVI = {"fbclid", "gclid", "igsh", "igshid"}


def _decouper(url: str) -> SplitResult:
    brut = url.strip()
    return urlsplit(brut if "://" in brut else "https://" + brut)


def _est_parametre_de_suivi(nom: str) -> bool:
    return nom.lower() in PARAMETRES_SUIVI or nom.lower().startswith("utm_")


def normaliser_url(url: str) -> str:
    """Clé de dédoublonnage. Seul le domaine est insensible à la casse : le chemin et
    les paramètres identifient le contenu (`photo.php?fbid=1`, `/p/AbC`). Dans le
    doute, garder deux entrées plutôt que de perdre un résultat."""
    morceaux = _decouper(url)
    parametres_utiles = sorted(
        (nom, valeur)
        for nom, valeur in parse_qsl(morceaux.query, keep_blank_values=True)
        if not _est_parametre_de_suivi(nom)
    )
    requete = f"?{urlencode(parametres_utiles)}" if parametres_utiles else ""
    return f"{domaine_de(url)}{morceaux.path.rstrip('/')}{requete}"


def domaine_de(url: str) -> str:
    return _decouper(url).netloc.lower().removeprefix("www.")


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
    pannes = 0
    for moteur in moteurs:
        try:
            bruts.extend(moteur.rechercher(image))
            sources.append(moteur.nom)
        except Exception:  # noqa: BLE001 — un moteur en panne n'arrête pas le scan
            sources.append(f"{moteur.nom}:echec")
            pannes += 1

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

    # « Rien trouvé » et « rien pu chercher » ne doivent jamais se confondre.
    if pannes == len(moteurs):
        scan.statut = "echec"
    elif pannes:
        scan.statut = "partiel"
    else:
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
