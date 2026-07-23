"""Adaptateur API TinEye (https://api.tineye.com).

Clé attendue dans la variable d'environnement TINEYE_API_KEY. Le format de
requête et de réponse suit l'API REST publique ; à revalider contre la
documentation en vigueur au moment de souscrire l'abonnement.
"""

from __future__ import annotations

import os

import httpx

from lot0.manifeste import Volontaire
from lot0.moteurs.base import MoteurRechercheInverse, ResultatBrut


class MoteurTinEye(MoteurRechercheInverse):
    nom = "tineye"
    URL = "https://api.tineye.com/rest/search/"

    def rechercher(self, volontaire: Volontaire) -> list[ResultatBrut]:
        cle = os.environ.get("TINEYE_API_KEY")
        if not cle:
            raise RuntimeError("TINEYE_API_KEY manquant dans l'environnement")

        assert volontaire.probe is not None
        with volontaire.probe.open("rb") as image:
            reponse = httpx.post(
                self.URL,
                headers={"x-api-key": cle},
                files={"image_upload": (volontaire.probe.name, image)},
                timeout=45,
            )
        reponse.raise_for_status()

        resultats: list[ResultatBrut] = []
        corps = reponse.json()
        for correspondance in corps.get("results", {}).get("matches", []):
            score = correspondance.get("score")
            for lien in correspondance.get("backlinks", []):
                url = lien.get("backlink") or lien.get("url")
                if url:
                    resultats.append(ResultatBrut(url=url, score=score))
        return resultats
