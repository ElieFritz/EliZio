"""Adaptateur Bing Visual Search.

Clé attendue dans BING_API_KEY (Ocp-Apim-Subscription-Key). On ne retient
que les actions « PagesIncluding » : les pages où l'image apparaît, ce qui
correspond à la question du Lot 0.
"""

from __future__ import annotations

import os

import httpx

from lot0.manifeste import Volontaire
from lot0.moteurs.base import MoteurRechercheInverse, ResultatBrut


class MoteurBing(MoteurRechercheInverse):
    nom = "bing"
    URL = "https://api.bing.microsoft.com/v7.0/images/visualsearch"

    def rechercher(self, volontaire: Volontaire) -> list[ResultatBrut]:
        cle = os.environ.get("BING_API_KEY")
        if not cle:
            raise RuntimeError("BING_API_KEY manquant dans l'environnement")

        assert volontaire.probe is not None
        with volontaire.probe.open("rb") as image:
            reponse = httpx.post(
                self.URL,
                headers={"Ocp-Apim-Subscription-Key": cle},
                files={"image": (volontaire.probe.name, image)},
                timeout=45,
            )
        reponse.raise_for_status()

        resultats: list[ResultatBrut] = []
        for etiquette in reponse.json().get("tags", []):
            for action in etiquette.get("actions", []):
                if action.get("actionType") != "PagesIncluding":
                    continue
                for valeur in action.get("data", {}).get("value", []):
                    url = valeur.get("hostPageUrl")
                    if url:
                        resultats.append(ResultatBrut(url=url, titre=valeur.get("name")))
        return resultats
