"""Interface commune des adaptateurs de reverse image search."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from lot0.manifeste import Volontaire


@dataclass
class ResultatBrut:
    url: str
    titre: str | None = None
    score: float | None = None


class MoteurRechercheInverse(ABC):
    nom: str = "?"
    # True si le moteur ne sait interroger qu'une image hébergée (probe_url).
    exige_url: bool = False

    def __init__(self, config: dict | None = None):
        self.config = config or {}

    def peut_interroger(self, volontaire: Volontaire) -> bool:
        if self.exige_url:
            return bool(volontaire.probe_url)
        return volontaire.probe is not None and volontaire.probe.exists()

    @abstractmethod
    def rechercher(self, volontaire: Volontaire) -> list[ResultatBrut]: ...
