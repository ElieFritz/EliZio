"""Alertes push différenciées par gravité (F2.2).

Interdits (§8.3) : aucune notification anxiogène, aucune alerte sans détection
réelle. En Mode Urgence, les notifications sont suspendues 72 h (§2).
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.modeles import Alerte, Utilisateur

TITRES = {
    "benin": "Nouvelle correspondance détectée",
    "surveiller": "Nouvelle correspondance à examiner",
    "preoccupant": "Correspondance préoccupante détectée",
    "critique": "Nous avons trouvé quelque chose d'important",
}

CORPS = {
    "benin": "Un nouveau résultat bénin est apparu. Rien d'urgent.",
    "surveiller": "Un nouveau résultat mérite un coup d'œil quand vous aurez un moment.",
    "preoccupant": "Un résultat préoccupant a été détecté. Ouvrez liZio pour agir.",
    "critique": "Ouvrez liZio dès que possible. Nous sommes prêts à vous accompagner.",
}


class FournisseurPush:
    def envoyer(self, utilisateur: Utilisateur, titre: str, corps: str) -> None:
        raise NotImplementedError


class PushConsole(FournisseurPush):
    def envoyer(self, utilisateur: Utilisateur, titre: str, corps: str) -> None:
        print(f"[PUSH -> {utilisateur.telephone}] {titre} — {corps}")


def notifier(db: Session, utilisateur: Utilisateur, gravite: str) -> None:
    suspendues = utilisateur.notifications_suspendues_jusqua
    if suspendues is not None and suspendues.tzinfo is None:
        suspendues = suspendues.replace(tzinfo=UTC)
    if suspendues is not None and suspendues > datetime.now(UTC):
        return  # Mode Urgence : silence complet.

    alerte = Alerte(
        utilisateur_id=utilisateur.id,
        gravite=gravite,
        titre=TITRES[gravite],
        corps=CORPS[gravite],
    )
    db.add(alerte)
    db.flush()
    PushConsole().envoyer(utilisateur, alerte.titre, alerte.corps)
