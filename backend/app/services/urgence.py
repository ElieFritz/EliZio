"""Mode Urgence (F1.7, §2).

L'interface devient un couloir : le backend fournit l'état et le protocole en
5 étapes. Bascule manuelle (bouton permanent) ou automatique (gravité critique).
Notifications suspendues 72 h, quotas totalement levés (voir services/plans.py).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.modeles import Utilisateur

PROTOCOLE = [
    {
        "etape": 1,
        "code": "respire",
        "titre": "Respire.",
        "contenu": "Ce n'est pas ta faute. C'est illégal. Ça se retire.",
        "action": "J'ai compris",
    },
    {
        "etape": 2,
        "code": "preuve",
        "titre": "On fige la preuve.",
        "contenu": "Génération automatique du dossier horodaté.",
        "action": "Générer le dossier",
    },
    {
        "etape": 3,
        "code": "rediffusion",
        "titre": "On bloque la rediffusion.",
        "contenu": "Une empreinte de l'image est calculée sur ton téléphone — "
        "l'image ne quitte jamais ton appareil.",
        "action": "Envoyer l'empreinte",
    },
    {
        "etape": 4,
        "code": "retrait",
        "titre": "On demande le retrait.",
        "contenu": "Signalements générés par plateforme, avec numéro de suivi.",
        "action": "Envoyer les signalements",
    },
    {
        "etape": 5,
        "code": "apres",
        "titre": "Et après.",
        "contenu": "Recours légal local, associations partenaires, procédure de plainte.",
        "action": "Terminer",
    },
]


def basculer_en_urgence(db: Session, utilisateur: Utilisateur) -> None:
    utilisateur.mode_actuel = "urgence"
    utilisateur.notifications_suspendues_jusqua = datetime.now(UTC) + timedelta(hours=72)
    db.flush()


def revenir_en_veille(db: Session, utilisateur: Utilisateur) -> None:
    """Bouton « Je vais mieux »."""
    utilisateur.mode_actuel = "veille"
    utilisateur.notifications_suspendues_jusqua = None
    db.flush()
