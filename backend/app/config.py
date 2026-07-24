"""Paramètres de l'application, surchargables par variables d'environnement LIZIO_*."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Parametres(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LIZIO_", env_file=".env", extra="ignore")

    base_de_donnees_url: str = "sqlite:///./lizio.db"
    secret_jetons: str = "a-changer-en-production-0000000000000000"

    duree_session_jours: int = 30
    duree_jeton_titularite_minutes: int = 5
    otp_duree_minutes: int = 10
    otp_essais_max: int = 5
    echecs_verification_avant_suspension: int = 5

    seuil_similarite: float = 0.68
    seuil_vivacite: float = 0.5

    # Fournisseurs : implémentations simulées en dev, réelles via configuration.
    fournisseur_sms: str = "console"
    fournisseur_push: str = "console"
    fournisseur_paiement: str = "simulateur"
    fournisseur_qualification: str = "heuristique"  # heuristique | anthropic
    modele_qualification: str = "claude-opus-4-8"
    moteurs_recherche: str = "simule"  # noms séparés par des virgules

    stockage_dossiers: Path = Path("stockage/dossiers")


parametres = Parametres()
