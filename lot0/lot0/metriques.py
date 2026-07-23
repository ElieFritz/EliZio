"""Synthèse des mesures : rappel par moteur, en union, équité par phototype."""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean, median


@dataclass
class MesureVolontaire:
    volontaire_id: str
    phototype_monk: int | None
    rappel_par_moteur: dict[str, float]
    rappel_union: float
    hors_verite_union: int = 0
    moteurs_ignores: list[str] = field(default_factory=list)


def tranche_monk(phototype: int | None) -> str:
    if phototype is None:
        return "non renseigné"
    if phototype <= 3:
        return "clair (Monk 1–3)"
    if phototype <= 7:
        return "intermédiaire (Monk 4–7)"
    return "foncé (Monk 8–10)"


@dataclass
class Synthese:
    rappel_moyen_par_moteur: dict[str, float]
    rappel_union_moyen: float
    rappel_union_median: float
    rappel_par_tranche_monk: dict[str, float]
    verdict: str  # go | pivot | no-go


def synthetiser(
    mesures: list[MesureVolontaire], seuil_go: float, seuil_pivot: float
) -> Synthese:
    if not mesures:
        raise ValueError("Aucune mesure à synthétiser")

    noms_moteurs = sorted({nom for m in mesures for nom in m.rappel_par_moteur})
    par_moteur = {
        nom: mean(m.rappel_par_moteur[nom] for m in mesures if nom in m.rappel_par_moteur)
        for nom in noms_moteurs
    }

    par_tranche: dict[str, list[float]] = {}
    for mesure in mesures:
        par_tranche.setdefault(tranche_monk(mesure.phototype_monk), []).append(
            mesure.rappel_union
        )

    unions = [m.rappel_union for m in mesures]
    union_moyen = mean(unions)
    if union_moyen >= seuil_go:
        verdict = "go"
    elif union_moyen >= seuil_pivot:
        verdict = "pivot"
    else:
        verdict = "no-go"

    return Synthese(
        rappel_moyen_par_moteur=par_moteur,
        rappel_union_moyen=union_moyen,
        rappel_union_median=median(unions),
        rappel_par_tranche_monk={t: mean(v) for t, v in par_tranche.items()},
        verdict=verdict,
    )
