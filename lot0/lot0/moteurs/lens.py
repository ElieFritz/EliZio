"""Adaptateur Google Lens via SerpAPI.

Clé attendue dans SERPAPI_API_KEY. Lens n'a pas d'API officielle d'upload :
ce moteur exige une probe hébergée (`probe_url`), à servir depuis un stockage
privé en URL signée à durée courte — jamais un hébergement public.
"""

from __future__ import annotations

import os

import httpx

from lot0.manifeste import Volontaire
from lot0.moteurs.base import MoteurRechercheInverse, ResultatBrut


class MoteurLens(MoteurRechercheInverse):
    nom = "lens"
    exige_url = True
    URL = "https://serpapi.com/search"

    def rechercher(self, volontaire: Volontaire) -> list[ResultatBrut]:
        cle = os.environ.get("SERPAPI_API_KEY")
        if not cle:
            raise RuntimeError("SERPAPI_API_KEY manquant dans l'environnement")

        reponse = httpx.get(
            self.URL,
            params={"engine": "google_lens", "url": volontaire.probe_url, "api_key": cle},
            timeout=60,
        )
        reponse.raise_for_status()

        return [
            ResultatBrut(url=valeur["link"], titre=valeur.get("title"))
            for valeur in reponse.json().get("visual_matches", [])
            if valeur.get("link")
        ]
