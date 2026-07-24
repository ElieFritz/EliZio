"""Agent de qualification (F1.6, §10.4).

Un appel structuré par résultat. Garde-fou : en cas de doute entre deux niveaux,
retenir le plus grave — un faux positif coûte une inquiétude, un faux négatif
coûte une victime non prise en charge.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field

from app.config import parametres

GRAVITES = ["benin", "surveiller", "preoccupant", "critique"]
TYPES = [
    "reprise_legitime",
    "reseau_social",
    "agregateur",
    "contenu_intime",
    "deepfake",
    "usurpation",
    "inconnu",
]


@dataclass
class EntreeQualification:
    domaine: str
    titre: str | None = None
    contexte: str | None = None
    similarite: float | None = None
    presence_ncii: bool = False
    anciennete_jours: int | None = None


class SortieQualification(BaseModel):
    gravite: str = Field(description="benin | surveiller | preoccupant | critique")
    type: str = Field(description=" | ".join(TYPES))
    confiance: float = Field(ge=0, le=1)
    action_recommandee: str
    justification: str = Field(description="Une phrase, affichée à l'utilisateur")


class AgentQualification:
    def qualifier(self, entree: EntreeQualification) -> SortieQualification:  # pragma: no cover
        raise NotImplementedError


class QualificationHeuristique(AgentQualification):
    """Classement par règles de domaine — utilisé en dev/tests et en repli si
    l'appel LLM échoue. Applique le garde-fou « le doute retient le plus grave »."""

    DOMAINES_INTIMES = ("porn", "xxx", "adult", "leak", "nude")
    RESEAUX_SOCIAUX = ("facebook.", "instagram.", "tiktok.", "x.com", "twitter.", "linkedin.")
    AGREGATEURS = ("pinterest.", "pimeyes", "images.google", "yandex")

    def qualifier(self, entree: EntreeQualification) -> SortieQualification:
        domaine = entree.domaine.lower()
        if entree.presence_ncii or any(m in domaine for m in self.DOMAINES_INTIMES):
            return SortieQualification(
                gravite="critique",
                type="contenu_intime",
                confiance=0.8,
                action_recommandee="urgence",
                justification="Le domaine suggère une diffusion de contenu intime.",
            )
        if any(domaine.startswith(m) or f".{m}" in domaine for m in self.RESEAUX_SOCIAUX):
            return SortieQualification(
                gravite="surveiller",
                type="reseau_social",
                confiance=0.6,
                action_recommandee="surveiller",
                justification="Présence sur un réseau social — vérifier qu'il s'agit bien de vous.",
            )
        if any(m in domaine for m in self.AGREGATEURS):
            return SortieQualification(
                gravite="preoccupant",
                type="agregateur",
                confiance=0.6,
                action_recommandee="signaler",
                justification="Un agrégateur d'images indexe cette photo.",
            )
        # Doute : jamais « benin » par défaut — on surveille.
        return SortieQualification(
            gravite="surveiller",
            type="inconnu",
            confiance=0.4,
            action_recommandee="surveiller",
            justification="Source non identifiée — à examiner.",
        )


PROMPT_SYSTEME = """Tu es l'agent de qualification de liZio, application de protection \
de l'image en ligne. On te donne une correspondance trouvée par recherche d'image \
inversée sur le visage de l'utilisateur. Classe-la.

Règles :
- gravite : benin | surveiller | preoccupant | critique. Critique = contenu intime, \
deepfake sexuel ou usurpation d'identité active.
- En cas de doute entre deux niveaux, retiens TOUJOURS le plus grave. Un faux positif \
coûte une inquiétude ; un faux négatif coûte une victime non prise en charge.
- justification : une seule phrase, en français, affichée telle quelle à l'utilisateur, \
factuelle et non anxiogène."""


class QualificationAnthropic(AgentQualification):
    """Appel LLM structuré (API Anthropic). Repli heuristique sur toute erreur."""

    def __init__(self, modele: str | None = None):
        self.modele = modele or parametres.modele_qualification
        self.repli = QualificationHeuristique()

    def qualifier(self, entree: EntreeQualification) -> SortieQualification:
        try:
            import anthropic

            client = anthropic.Anthropic()
            reponse = client.messages.parse(
                model=self.modele,
                max_tokens=1024,
                system=PROMPT_SYSTEME,
                messages=[
                    {
                        "role": "user",
                        "content": (
                            f"domaine: {entree.domaine}\n"
                            f"titre: {entree.titre or '—'}\n"
                            f"contexte: {entree.contexte or '—'}\n"
                            f"similarite: {entree.similarite}\n"
                            f"presence_ncii: {entree.presence_ncii}\n"
                            f"anciennete_jours: {entree.anciennete_jours}"
                        ),
                    }
                ],
                output_format=SortieQualification,
            )
            sortie = reponse.parsed_output
            if sortie is None or sortie.gravite not in GRAVITES:
                return self.repli.qualifier(entree)
            return sortie
        except Exception:  # noqa: BLE001 — repli heuristique sur toute erreur LLM
            # Le repli applique le garde-fou ; la qualification n'échoue jamais.
            return self.repli.qualifier(entree)


def construire_agent() -> AgentQualification:
    if parametres.fournisseur_qualification == "anthropic":
        return QualificationAnthropic()
    return QualificationHeuristique()
