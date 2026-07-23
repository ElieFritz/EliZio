"""Registre des moteurs de reverse image search disponibles."""

from __future__ import annotations

from lot0.moteurs.base import MoteurRechercheInverse, ResultatBrut
from lot0.moteurs.bing import MoteurBing
from lot0.moteurs.lens import MoteurLens
from lot0.moteurs.simule import MoteurSimule
from lot0.moteurs.tineye import MoteurTinEye

REGISTRE: dict[str, type[MoteurRechercheInverse]] = {
    MoteurSimule.nom: MoteurSimule,
    MoteurTinEye.nom: MoteurTinEye,
    MoteurBing.nom: MoteurBing,
    MoteurLens.nom: MoteurLens,
}

__all__ = ["REGISTRE", "MoteurRechercheInverse", "ResultatBrut", "construire_moteurs"]


def construire_moteurs(configs: dict[str, dict | None]) -> list[MoteurRechercheInverse]:
    moteurs = []
    for nom, config in configs.items():
        if nom not in REGISTRE:
            raise ValueError(f"Moteur inconnu : {nom} (disponibles : {', '.join(sorted(REGISTRE))})")
        moteurs.append(REGISTRE[nom](config))
    return moteurs
