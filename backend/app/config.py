"""Paramètres de l'application, surchargables par variables d'environnement LIZIO_*."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

SECRET_JETONS_PAR_DEFAUT = "a-changer-en-production-0000000000000000"
LONGUEUR_MIN_SECRET = 32


class Parametres(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LIZIO_", env_file=".env", extra="ignore")

    # Sûr par défaut : seul « dev » tolère le secret par défaut, qui est public.
    environnement: str = "production"  # production | dev

    base_de_donnees_url: str = "sqlite:///./lizio.db"
    secret_jetons: str = SECRET_JETONS_PAR_DEFAUT
    # Secret partagé avec l'agrégateur de paiement ; absent = webhook refusé.
    secret_webhook_paiement: str | None = None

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

    def verifier_secrets(self) -> None:
        """Refuse le démarrage hors dev si le secret des jetons est connu ou trop court :
        n'importe qui pourrait sinon forger une session."""
        if self.environnement == "dev":
            return
        if (
            self.secret_jetons == SECRET_JETONS_PAR_DEFAUT
            or len(self.secret_jetons) < LONGUEUR_MIN_SECRET
        ):
            raise RuntimeError(
                "LIZIO_SECRET_JETONS doit être défini avec une valeur aléatoire d'au moins "
                f"{LONGUEUR_MIN_SECRET} caractères (en local : LIZIO_ENVIRONNEMENT=dev)."
            )


parametres = Parametres()
