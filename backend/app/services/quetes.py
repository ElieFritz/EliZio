"""Quêtes de protection (F2.5, §7.2).

On gamifie la prévention, jamais la détection : aucune quête n'est liée au fait
de trouver quelque chose. Chaque quête accomplie fait monter le score et
débloque la suivante ; progression en chemin, pas de grille de badges.
"""

from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modeles import QueteUtilisateur, Utilisateur
from app.services import score

# effet : clé de `utilisateur.declarations` passée à True à la complétion.
CATALOGUE: list[dict] = [
    # Parcours Fondations
    {"code": "verrouiller_comptes", "parcours": "fondations", "ordre": 1,
     "titre": "Passer ses profils sociaux en privé", "effet": "comptes_prives"},
    {"code": "activer_2fa", "parcours": "fondations", "ordre": 2,
     "titre": "Activer la double authentification", "effet": "deux_fa"},
    {"code": "retirer_photos_anciennes", "parcours": "fondations", "ordre": 3,
     "titre": "Retirer les photos publiques anciennes", "effet": None},
    {"code": "nettoyer_comptes", "parcours": "fondations", "ordre": 4,
     "titre": "Nettoyer les comptes inutilisés", "effet": None},
    # Parcours Vigilance
    {"code": "activer_veille", "parcours": "vigilance", "ordre": 1,
     "titre": "Activer la veille continue", "effet": None},
    {"code": "definir_alertes", "parcours": "vigilance", "ordre": 2,
     "titre": "Définir ses alertes", "effet": None},
    {"code": "ajouter_pseudonymes", "parcours": "vigilance", "ordre": 3,
     "titre": "Ajouter ses pseudonymes", "effet": None},
    {"code": "scan_mensuel", "parcours": "vigilance", "ordre": 4,
     "titre": "Effectuer un scan ce mois-ci", "effet": None},
    # Parcours Bouclier
    {"code": "proteger_proche", "parcours": "bouclier", "ordre": 1,
     "titre": "Protéger un proche", "effet": None},
    {"code": "comprendre_droits", "parcours": "bouclier", "ordre": 2,
     "titre": "Comprendre ses droits", "effet": None},
    {"code": "preparer_dossier_type", "parcours": "bouclier", "ordre": 3,
     "titre": "Préparer son dossier type", "effet": None},
    {"code": "identifier_recours", "parcours": "bouclier", "ordre": 4,
     "titre": "Identifier son recours local", "effet": None},
]

_PAR_CODE = {q["code"]: q for q in CATALOGUE}


def etat_quetes(db: Session, utilisateur: Utilisateur) -> list[dict]:
    completees = {
        q.quete_code
        for q in db.scalars(
            select(QueteUtilisateur).where(QueteUtilisateur.utilisateur_id == utilisateur.id)
        )
    }
    etat = []
    for quete in CATALOGUE:
        precedente = next(
            (
                q
                for q in CATALOGUE
                if q["parcours"] == quete["parcours"] and q["ordre"] == quete["ordre"] - 1
            ),
            None,
        )
        debloquee = precedente is None or precedente["code"] in completees
        etat.append(
            {
                "code": quete["code"],
                "parcours": quete["parcours"],
                "titre": quete["titre"],
                "statut": "complete"
                if quete["code"] in completees
                else ("disponible" if debloquee else "verrouillee"),
            }
        )
    return etat


def completer_quete(db: Session, utilisateur: Utilisateur, code: str) -> dict:
    if code not in _PAR_CODE:
        raise HTTPException(404, "Quête inconnue")
    etat = {q["code"]: q["statut"] for q in etat_quetes(db, utilisateur)}
    if etat[code] == "complete":
        raise HTTPException(409, "Quête déjà accomplie")
    if etat[code] == "verrouillee":
        raise HTTPException(409, "Terminer d'abord la quête précédente du parcours")

    db.add(QueteUtilisateur(utilisateur_id=utilisateur.id, quete_code=code))
    effet = _PAR_CODE[code]["effet"]
    if effet:
        declarations = dict(utilisateur.declarations or {})
        declarations[effet] = True
        utilisateur.declarations = declarations
    db.flush()
    nouveau_score = score.calculer_score(db, utilisateur)
    return {"quete": code, "score": nouveau_score.valeur}
