"""Moteur simulé : rejoue des résultats fournis dans le manifeste.

Sert aux tests du pipeline et aux répétitions à blanc du protocole sans
consommer de quota API. Config attendue :

    moteurs:
      simule:
        resultats:
          <volontaire_id>: [url, ...]
"""

from __future__ import annotations

from lot0.manifeste import Volontaire
from lot0.moteurs.base import MoteurRechercheInverse, ResultatBrut


class MoteurSimule(MoteurRechercheInverse):
    nom = "simule"

    def peut_interroger(self, volontaire: Volontaire) -> bool:
        return True

    def rechercher(self, volontaire: Volontaire) -> list[ResultatBrut]:
        urls = self.config.get("resultats", {}).get(volontaire.id, [])
        return [ResultatBrut(url=url) for url in urls]
