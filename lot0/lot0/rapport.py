"""Génération des rapports : markdown lisible et JSON exploitable."""

from __future__ import annotations

from dataclasses import asdict
from datetime import UTC, datetime

from lot0.manifeste import Manifeste
from lot0.metriques import MesureVolontaire, Synthese

INTERPRETATIONS = {
    "go": "Le rappel moyen atteint le seuil : la recherche par visage est viable, "
    "le Lot 1 peut démarrer.",
    "pivot": "Rappel intermédiaire : repositionner sur la veille par nom et le moteur "
    "de retrait, en gardant la recherche par visage en complément best-effort.",
    "no-go": "Rappel insuffisant : ne pas construire le produit autour de la recherche "
    "par visage (cahier des charges §16, risque critique).",
}


def _pct(valeur: float) -> str:
    return f"{valeur * 100:.0f} %"


def generer_markdown(
    manifeste: Manifeste, mesures: list[MesureVolontaire], synthese: Synthese
) -> str:
    lignes = [
        f"# Rapport Lot 0 — {manifeste.etude}",
        "",
        (
            f"Généré le {datetime.now(UTC):%Y-%m-%d %H:%M} UTC — {len(mesures)} volontaire(s), "
            f"seuil go {_pct(manifeste.seuil_go)}, seuil pivot {_pct(manifeste.seuil_pivot)}."
        ),
        "",
        f"## Verdict : **{synthese.verdict.upper()}**",
        "",
        INTERPRETATIONS[synthese.verdict],
        "",
        "## Rappel par moteur",
        "",
        "| Moteur | Rappel moyen |",
        "|---|---|",
        *[f"| {nom} | {_pct(r)} |" for nom, r in synthese.rappel_moyen_par_moteur.items()],
        (
            f"| **union** | **{_pct(synthese.rappel_union_moyen)}** "
            f"(médiane {_pct(synthese.rappel_union_median)}) |"
        ),
        "",
        "## Équité par carnation (échelle Monk)",
        "",
        "| Tranche | Rappel union moyen |",
        "|---|---|",
        *[f"| {t} | {_pct(r)} |" for t, r in synthese.rappel_par_tranche_monk.items()],
        "",
        (
            "Un écart marqué entre tranches signale une iniquité des index publics, à mesurer "
            "et documenter dans l'analyse d'impact (cahier des charges §17.5)."
        ),
        "",
        "## Détail par volontaire",
        "",
        "| Volontaire | Monk | Rappel union | Hors vérité terrain | Moteurs ignorés |",
        "|---|---|---|---|---|",
    ]
    for m in mesures:
        lignes.append(
            f"| {m.volontaire_id} | {m.phototype_monk or '—'} | {_pct(m.rappel_union)} "
            f"| {m.hors_verite_union} | {', '.join(m.moteurs_ignores) or '—'} |"
        )
    lignes += [
        "",
        (
            "Les URLs « hors vérité terrain » sont à revoir manuellement : soit des faux "
            "positifs, soit des diffusions réelles inconnues du volontaire — précisément "
            "celles que le produit doit savoir trouver."
        ),
        "",
    ]
    return "\n".join(lignes)


def generer_json(
    manifeste: Manifeste, mesures: list[MesureVolontaire], synthese: Synthese
) -> dict:
    return {
        "etude": manifeste.etude,
        "genere_le": datetime.now(UTC).isoformat(timespec="seconds"),
        "seuils": {"go": manifeste.seuil_go, "pivot": manifeste.seuil_pivot},
        "verdict": synthese.verdict,
        "rappel_union": {
            "moyen": synthese.rappel_union_moyen,
            "median": synthese.rappel_union_median,
        },
        "rappel_par_moteur": synthese.rappel_moyen_par_moteur,
        "rappel_par_tranche_monk": synthese.rappel_par_tranche_monk,
        "volontaires": [asdict(m) for m in mesures],
    }
