"""Normalisation d'URL et appariement des résultats à la vérité terrain."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlsplit


def normaliser_url(url: str) -> str:
    """`HTTPS://WWW.Site.com/Page/?a=1#b` → `site.com/page`."""
    brut = url.strip()
    if "://" not in brut:
        brut = "https://" + brut
    morceaux = urlsplit(brut.lower())
    hote = morceaux.netloc.removeprefix("www.")
    chemin = morceaux.path.rstrip("/")
    return f"{hote}{chemin}"


@dataclass
class Appariement:
    trouvees: set[str]  # entrées de vérité terrain retrouvées (telles qu'écrites)
    manquees: set[str]
    hors_verite: list[str]  # URLs retournées non couvertes par la vérité terrain

    @property
    def rappel(self) -> float:
        total = len(self.trouvees) + len(self.manquees)
        return len(self.trouvees) / total if total else 0.0


def apparier(urls_resultats: list[str], verite_terrain: list[str]) -> Appariement:
    """Une entrée de vérité terrain sans chemin (« site.com ») matche tout son
    domaine ; une entrée avec chemin exige l'URL exacte après normalisation."""
    normalisees = {normaliser_url(u) for u in urls_resultats}
    domaines = {n.split("/", 1)[0] for n in normalisees}

    trouvees: set[str] = set()
    manquees: set[str] = set()
    couvertes: set[str] = set()

    for entree in verite_terrain:
        cible = normaliser_url(entree)
        if "/" not in cible:
            if cible in domaines:
                trouvees.add(entree)
                couvertes |= {n for n in normalisees if n.split("/", 1)[0] == cible}
            else:
                manquees.add(entree)
        elif cible in normalisees:
            trouvees.add(entree)
            couvertes.add(cible)
        else:
            manquees.add(entree)

    return Appariement(
        trouvees=trouvees,
        manquees=manquees,
        hors_verite=sorted(normalisees - couvertes),
    )
