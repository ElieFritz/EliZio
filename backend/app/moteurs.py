"""Adaptateurs de reverse image search côté serveur (F1.4).

L'image reçue par l'orchestrateur provient exclusivement du flux liveness validé
par jeton de titularité (Loi 1). Elle est tenue en mémoire, transmise aux moteurs,
puis oubliée — jamais écrite sur disque ni en base (invariant §11).
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

import httpx


@dataclass
class ResultatBrut:
    url: str
    titre: str | None = None
    score: float | None = None


class MoteurRechercheInverse(ABC):
    nom: str = "?"

    @abstractmethod
    def rechercher(self, image: bytes) -> list[ResultatBrut]: ...


class MoteurSimule(MoteurRechercheInverse):
    """Moteur de dev : rejoue les résultats du registre de classe (rempli par
    les tests ou une configuration de démo)."""

    nom = "simule"
    resultats: ClassVar[list[ResultatBrut]] = []

    def rechercher(self, image: bytes) -> list[ResultatBrut]:
        return list(MoteurSimule.resultats)


class MoteurTinEye(MoteurRechercheInverse):
    nom = "tineye"
    URL = "https://api.tineye.com/rest/search/"

    def rechercher(self, image: bytes) -> list[ResultatBrut]:
        cle = os.environ.get("TINEYE_API_KEY")
        if not cle:
            raise RuntimeError("TINEYE_API_KEY manquant")
        reponse = httpx.post(
            self.URL,
            headers={"x-api-key": cle},
            files={"image_upload": ("capture.jpg", image)},
            timeout=45,
        )
        reponse.raise_for_status()
        resultats = []
        for corr in reponse.json().get("results", {}).get("matches", []):
            for lien in corr.get("backlinks", []):
                url = lien.get("backlink") or lien.get("url")
                if url:
                    resultats.append(ResultatBrut(url=url, score=corr.get("score")))
        return resultats


class MoteurBing(MoteurRechercheInverse):
    nom = "bing"
    URL = "https://api.bing.microsoft.com/v7.0/images/visualsearch"

    def rechercher(self, image: bytes) -> list[ResultatBrut]:
        cle = os.environ.get("BING_API_KEY")
        if not cle:
            raise RuntimeError("BING_API_KEY manquant")
        reponse = httpx.post(
            self.URL,
            headers={"Ocp-Apim-Subscription-Key": cle},
            files={"image": ("capture.jpg", image)},
            timeout=45,
        )
        reponse.raise_for_status()
        resultats = []
        for etiquette in reponse.json().get("tags", []):
            for action in etiquette.get("actions", []):
                if action.get("actionType") != "PagesIncluding":
                    continue
                for valeur in action.get("data", {}).get("value", []):
                    if valeur.get("hostPageUrl"):
                        resultats.append(
                            ResultatBrut(url=valeur["hostPageUrl"], titre=valeur.get("name"))
                        )
        return resultats


REGISTRE: dict[str, type[MoteurRechercheInverse]] = {
    MoteurSimule.nom: MoteurSimule,
    MoteurTinEye.nom: MoteurTinEye,
    MoteurBing.nom: MoteurBing,
}


def construire_moteurs(noms: str) -> list[MoteurRechercheInverse]:
    moteurs = []
    for nom in [n.strip() for n in noms.split(",") if n.strip()]:
        if nom not in REGISTRE:
            raise ValueError(f"Moteur inconnu : {nom}")
        moteurs.append(REGISTRE[nom]())
    return moteurs
