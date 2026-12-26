"""Point d'entrée de l'API liZio.

Les trois lois du cahier des charges (§1) s'appliquent à tout ce qui est exposé
ici — la suite backend/tests/test_trois_lois.py les vérifie à chaque build :
aucune recherche sans jeton de titularité, une seule route acceptant une image
(le scan, jeton exigé), aucune donnée biométrique en clair.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import parametres
from app.db import initialiser
from app.routeurs import biometrie, comptes, dossiers, paiements, protection, scans, urgence


@asynccontextmanager
async def cycle_de_vie(app: FastAPI):
    parametres.verifier_secrets()
    initialiser(parametres.base_de_donnees_url)
    yield


app = FastAPI(
    title="liZio API",
    version="0.2.0",
    description="Orchestrateur de recherche, qualification et dossiers de preuve.",
    lifespan=cycle_de_vie,
)

app.include_router(comptes.routeur)
app.include_router(biometrie.routeur)
app.include_router(scans.routeur)
app.include_router(urgence.routeur)
app.include_router(protection.routeur)
app.include_router(dossiers.routeur)
app.include_router(paiements.routeur)


@app.get("/health", tags=["infra"])
def health() -> dict[str, str]:
    return {"statut": "ok"}
