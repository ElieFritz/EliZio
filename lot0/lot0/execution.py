"""Exécution de l'étude : chaque moteur est interrogé pour chaque volontaire.

Un moteur en échec (quota, clé absente, panne) est consigné dans
`moteurs_ignores` et n'invalide pas la mesure des autres — la donnée
d'union reste exploitable, le rapport signale ce qui manque.
"""

from __future__ import annotations

from lot0.correspondance import apparier
from lot0.manifeste import Manifeste
from lot0.metriques import MesureVolontaire, Synthese, synthetiser
from lot0.moteurs import construire_moteurs


def executer(manifeste: Manifeste) -> tuple[list[MesureVolontaire], Synthese]:
    moteurs = construire_moteurs(manifeste.moteurs)
    mesures: list[MesureVolontaire] = []

    for volontaire in manifeste.volontaires:
        rappels: dict[str, float] = {}
        toutes_urls: list[str] = []
        ignores: list[str] = []

        for moteur in moteurs:
            if not moteur.peut_interroger(volontaire):
                ignores.append(f"{moteur.nom} (entrée manquante)")
                continue
            try:
                resultats = moteur.rechercher(volontaire)
            except Exception as erreur:  # noqa: BLE001 — un moteur en panne n'arrête pas l'étude
                ignores.append(f"{moteur.nom} (échec : {erreur})")
                continue
            urls = [r.url for r in resultats]
            rappels[moteur.nom] = apparier(urls, volontaire.verite_terrain).rappel
            toutes_urls.extend(urls)

        union = apparier(toutes_urls, volontaire.verite_terrain)
        mesures.append(
            MesureVolontaire(
                volontaire_id=volontaire.id,
                phototype_monk=volontaire.phototype_monk,
                rappel_par_moteur=rappels,
                rappel_union=union.rappel,
                hors_verite_union=len(union.hors_verite),
                moteurs_ignores=ignores,
            )
        )

    return mesures, synthetiser(mesures, manifeste.seuil_go, manifeste.seuil_pivot)
