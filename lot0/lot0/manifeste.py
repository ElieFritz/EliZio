"""Chargement et validation du manifeste d'étude (YAML)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, model_validator


class ErreurConsentement(Exception):
    """Levée quand un volontaire n'a pas de consentement écrit daté."""


class Volontaire(BaseModel):
    id: str
    consentement: bool = False
    consentement_date: date | None = None
    phototype_monk: int | None = Field(default=None, ge=1, le=10)
    # Photo requête locale, jamais publiée, supprimée à la fin de l'étude.
    probe: Path | None = None
    # Version hébergée de la probe (URL privée signée) pour les moteurs qui
    # ne savent interroger qu'une image en ligne.
    probe_url: str | None = None
    # URLs publiques où le volontaire sait que des photos de lui existent.
    # Une entrée sans chemin (« blog.example ») couvre tout le domaine.
    verite_terrain: list[str] = Field(min_length=1)


class Manifeste(BaseModel):
    etude: str
    seuil_go: float = Field(default=0.40, ge=0, le=1)
    seuil_pivot: float = Field(default=0.20, ge=0, le=1)
    moteurs: dict[str, dict | None] = {}
    volontaires: list[Volontaire] = Field(min_length=1)

    @model_validator(mode="after")
    def _verifier_seuils(self) -> Manifeste:
        if self.seuil_pivot > self.seuil_go:
            raise ValueError("seuil_pivot doit être inférieur ou égal à seuil_go")
        return self


def charger_manifeste(chemin: Path | str) -> Manifeste:
    """Charge le manifeste et refuse toute étude sans consentements complets."""
    chemin = Path(chemin)
    donnees = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    manifeste = Manifeste.model_validate(donnees)

    for volontaire in manifeste.volontaires:
        if volontaire.probe is not None and not volontaire.probe.is_absolute():
            volontaire.probe = chemin.parent / volontaire.probe

    sans_consentement = [
        v.id for v in manifeste.volontaires if not (v.consentement and v.consentement_date)
    ]
    if sans_consentement:
        raise ErreurConsentement(
            "Consentement manquant ou non daté pour : "
            + ", ".join(sans_consentement)
            + ". Aucune recherche n'est lancée sans consentement écrit préalable."
        )
    return manifeste
