"""Modèle de données (cahier des charges §11, étendu Lot 2).

Invariant absolu : aucune table ne contient d'image. La seule colonne binaire
autorisée est `gabarits_biometriques.vecteur_chiffre` — un vecteur chiffré sur
l'appareil, jamais une image. Les tests des trois lois le vérifient.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, LargeBinary, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def _id() -> str:
    return str(uuid.uuid4())


def maintenant() -> datetime:
    return datetime.now(UTC)


class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    telephone: Mapped[str] = mapped_column(String, unique=True, index=True)
    statut: Mapped[str] = mapped_column(String, default="actif")  # actif | suspendu
    plan: Mapped[str] = mapped_column(String, default="gratuit")
    mode_actuel: Mapped[str] = mapped_column(String, default="veille")  # veille | urgence
    consentement_horodate: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)

    # Déclaratif vérifiable pour le score (quêtes Fondations) :
    # {"comptes_prives": bool, "deux_fa": bool}
    declarations: Mapped[dict] = mapped_column(JSON, default=dict)

    frequence_veille: Mapped[str | None] = mapped_column(String)  # hebdomadaire | quotidienne
    notifications_suspendues_jusqua: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    veille_offerte_jusqua: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    code_parrainage: Mapped[str | None] = mapped_column(String, unique=True)
    famille_proprietaire_id: Mapped[str | None] = mapped_column(
        ForeignKey("utilisateurs.id")
    )


class CodeOTP(Base):
    __tablename__ = "codes_otp"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    telephone: Mapped[str] = mapped_column(String, index=True)
    code_hache: Mapped[str] = mapped_column(String)
    expire_le: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    essais: Mapped[int] = mapped_column(Integer, default=0)
    utilise: Mapped[bool] = mapped_column(default=False)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)


class GabaritBiometrique(Base):
    __tablename__ = "gabarits_biometriques"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), unique=True)
    # Vecteur chiffré par une clé du Keystore/Secure Enclave de l'appareil.
    # Jamais une image, jamais un vecteur en clair (Loi 3).
    vecteur_chiffre: Mapped[bytes] = mapped_column(LargeBinary)
    version_modele: Mapped[str] = mapped_column(String)
    algo_chiffrement: Mapped[str] = mapped_column(String)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)
    expire_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # 24 mois max


class SessionVerification(Base):
    __tablename__ = "sessions_verification"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    empreinte_appareil: Mapped[str] = mapped_column(String)
    defis_tires: Mapped[list] = mapped_column(JSON, default=list)
    score_vivacite: Mapped[float] = mapped_column(Float)
    score_similarite: Mapped[float] = mapped_column(Float)
    resultat: Mapped[str] = mapped_column(String)  # succes | echec
    jeton_hache: Mapped[str | None] = mapped_column(String, index=True)
    jeton_utilise: Mapped[bool] = mapped_column(default=False)
    expire_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)


class Scan(Base):
    __tablename__ = "scans"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    session_verification_id: Mapped[str | None] = mapped_column(
        ForeignKey("sessions_verification.id")
    )
    type: Mapped[str] = mapped_column(String, default="manuel")  # manuel | veille
    # en_cours | termine | partiel (une source en panne) | echec (toutes en panne)
    statut: Mapped[str] = mapped_column(String, default="termine")
    sources_interrogees: Mapped[list] = mapped_column(JSON, default=list)
    demarre_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)
    termine_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Correspondance(Base):
    __tablename__ = "correspondances"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    scan_id: Mapped[str] = mapped_column(ForeignKey("scans.id"), index=True)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    url_source: Mapped[str] = mapped_column(String)
    domaine: Mapped[str] = mapped_column(String)
    phash: Mapped[str | None] = mapped_column(String)
    similarite: Mapped[float | None] = mapped_column(Float)
    gravite: Mapped[str] = mapped_column(String)  # benin | surveiller | preoccupant | critique
    type: Mapped[str] = mapped_column(String, default="inconnu")
    confiance: Mapped[float | None] = mapped_column(Float)
    justification: Mapped[str | None] = mapped_column(String)
    # nouveau | surveille | signale | retire | ignore
    statut: Mapped[str] = mapped_column(String, default="nouveau")
    premiere_detection: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=maintenant
    )
    derniere_vue: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)


class DossierPreuve(Base):
    __tablename__ = "dossiers_preuve"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    correspondances: Mapped[list] = mapped_column(JSON, default=list)
    chemin_document: Mapped[str] = mapped_column(String)
    hash_sha256: Mapped[str] = mapped_column(String)
    horodatage_certifie: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=maintenant
    )
    genere_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)


class DemandeRetrait(Base):
    __tablename__ = "demandes_retrait"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    correspondance_id: Mapped[str] = mapped_column(ForeignKey("correspondances.id"), index=True)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    plateforme: Mapped[str] = mapped_column(String)
    canal: Mapped[str] = mapped_column(String)  # api | formulaire | email
    texte_signalement: Mapped[str] = mapped_column(String)
    # envoye -> accuse_reception -> en_examen -> retire | refuse
    statut: Mapped[str] = mapped_column(String, default="envoye")
    reference_externe: Mapped[str | None] = mapped_column(String)
    envoye_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)
    relance_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    relances: Mapped[int] = mapped_column(Integer, default=0)
    resolu_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ScoreVulnerabilite(Base):
    __tablename__ = "scores_vulnerabilite"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    valeur: Mapped[int] = mapped_column(Integer)
    composantes: Mapped[dict] = mapped_column(JSON, default=dict)
    calcule_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)


class QueteUtilisateur(Base):
    __tablename__ = "quetes_utilisateur"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    quete_code: Mapped[str] = mapped_column(String)
    statut: Mapped[str] = mapped_column(String, default="complete")
    complete_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)


class Abonnement(Base):
    __tablename__ = "abonnements"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    plan: Mapped[str] = mapped_column(String)
    statut: Mapped[str] = mapped_column(String, default="en_attente")  # actif | echec | resilie
    moyen_paiement: Mapped[str] = mapped_column(String)  # mtn_momo | orange_money | carte
    periode_fin: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    grace_jusqua: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reference_paiement: Mapped[str | None] = mapped_column(String, index=True)
    transactions: Mapped[list] = mapped_column(JSON, default=list)


class EmpreinteNCII(Base):
    __tablename__ = "empreintes_ncii"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    # Empreinte calculée sur l'appareil (l'image ne transite jamais — F2.4).
    empreinte: Mapped[str] = mapped_column(String)
    algo: Mapped[str] = mapped_column(String, default="pdq")
    consentement_horodate: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=maintenant
    )
    partenaire_reference: Mapped[str | None] = mapped_column(String)
    transmise_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class IdentiteVeille(Base):
    __tablename__ = "identites_veille"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    valeur: Mapped[str] = mapped_column(String)
    type: Mapped[str] = mapped_column(String, default="pseudonyme")  # nom | pseudonyme


class Alerte(Base):
    __tablename__ = "alertes"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    utilisateur_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    gravite: Mapped[str] = mapped_column(String)
    titre: Mapped[str] = mapped_column(String)
    corps: Mapped[str] = mapped_column(String)
    envoyee_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)
    traitee_le: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Parrainage(Base):
    __tablename__ = "parrainages"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_id)
    parrain_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    filleul_id: Mapped[str] = mapped_column(ForeignKey("utilisateurs.id"), unique=True)
    cree_le: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=maintenant)
