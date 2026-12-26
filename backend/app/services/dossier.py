"""Dossier de preuve (F1.8) : document horodaté, hash SHA-256, URLs, métadonnées.

Rendu PDF via WeasyPrint quand la bibliothèque est disponible (elle exige
Pango/GTK) ; sinon le document HTML est archivé tel quel — même contenu,
même hash, même valeur d'horodatage. Les captures de page (screenshots)
sont un point d'intégration V1 (navigateur headless), noté ci-dessous.
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import parametres
from app.modeles import Correspondance, DossierPreuve, Utilisateur

GABARIT = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Dossier de preuve liZio</title></head>
<body>
<h1>Dossier de preuve — liZio</h1>
<p>Dossier n° {identifiant}</p>
<p>Généré le {horodatage} (UTC)</p>
<p>Titulaire : compte n° {utilisateur_id}</p>
<hr>
{sections}
<hr>
<p>Ce document a été généré automatiquement par liZio. Son empreinte SHA-256,
calculée sur le présent contenu, fait foi de son intégrité.</p>
</body></html>
"""

SECTION = """<section>
<h2>Correspondance {index}</h2>
<ul>
<li>URL source : {url}</li>
<li>Domaine : {domaine}</li>
<li>Première détection : {premiere_detection} (UTC)</li>
<li>Dernière vue : {derniere_vue} (UTC)</li>
<li>Gravité : {gravite} — type : {type}</li>
<li>Indice de similarité : {similarite}</li>
</ul>
<!-- TODO V1 : capture de page horodatée via navigateur headless (Playwright). -->
</section>
"""


def supprimer_fichiers(db: Session, utilisateur: Utilisateur) -> None:
    """Droit à l'effacement : retire du disque les dossiers de l'utilisateur."""
    chemins = db.scalars(
        select(DossierPreuve.chemin_document).where(
            DossierPreuve.utilisateur_id == utilisateur.id
        )
    ).all()
    for chemin in chemins:
        if chemin:
            Path(chemin).unlink(missing_ok=True)


def generer_dossier(
    db: Session, utilisateur: Utilisateur, correspondance_ids: list[str]
) -> DossierPreuve:
    correspondances = db.scalars(
        select(Correspondance).where(
            Correspondance.id.in_(correspondance_ids),
            Correspondance.utilisateur_id == utilisateur.id,
        )
    ).all()

    horodatage = datetime.now(UTC)
    sections = "".join(
        SECTION.format(
            index=i + 1,
            url=c.url_source,
            domaine=c.domaine,
            premiere_detection=c.premiere_detection,
            derniere_vue=c.derniere_vue,
            gravite=c.gravite,
            type=c.type,
            similarite=c.similarite if c.similarite is not None else "—",
        )
        for i, c in enumerate(correspondances)
    )

    dossier = DossierPreuve(
        utilisateur_id=utilisateur.id,
        correspondances=[c.id for c in correspondances],
        chemin_document="",
        hash_sha256="",
        horodatage_certifie=horodatage,
    )
    db.add(dossier)
    db.flush()

    html = GABARIT.format(
        identifiant=dossier.id,
        horodatage=horodatage.isoformat(timespec="seconds"),
        utilisateur_id=utilisateur.id,
        sections=sections,
    )
    dossier.hash_sha256 = hashlib.sha256(html.encode("utf-8")).hexdigest()

    parametres.stockage_dossiers.mkdir(parents=True, exist_ok=True)
    try:
        from weasyprint import HTML  # dépendance optionnelle (extra "pdf")

        chemin = parametres.stockage_dossiers / f"{dossier.id}.pdf"
        HTML(string=html).write_pdf(str(chemin))
    except ImportError:
        chemin = parametres.stockage_dossiers / f"{dossier.id}.html"
        chemin.write_text(html, encoding="utf-8")

    dossier.chemin_document = str(chemin)
    db.flush()
    return dossier
