"""Point d'entrée de l'API liZio.

Les trois lois du cahier des charges (§1) s'appliquent à tout ce qui est
exposé ici : aucune route de recherche sans jeton de titularité, aucun
upload d'image, aucune donnée biométrique en clair.
"""

from fastapi import FastAPI

app = FastAPI(
    title="liZio API",
    version="0.1.0",
    description="Orchestrateur de recherche, qualification et dossiers de preuve.",
)


@app.get("/health", tags=["infra"])
def health() -> dict[str, str]:
    return {"statut": "ok"}
