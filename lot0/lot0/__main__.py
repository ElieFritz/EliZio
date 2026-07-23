"""CLI du harnais Lot 0 : `python -m lot0 manifeste.yaml [--sortie rapports]`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from lot0.execution import executer
from lot0.manifeste import ErreurConsentement, charger_manifeste
from lot0.rapport import generer_json, generer_markdown


def main(argv: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(
        prog="lot0",
        description="Mesure du taux de rappel des moteurs de reverse image search "
        "sur des volontaires consentants.",
    )
    analyseur.add_argument("manifeste", type=Path, help="chemin du manifeste YAML de l'étude")
    analyseur.add_argument(
        "--sortie", type=Path, default=Path("rapports"), help="répertoire des rapports générés"
    )
    args = analyseur.parse_args(argv)

    try:
        manifeste = charger_manifeste(args.manifeste)
    except ErreurConsentement as erreur:
        print(f"REFUS : {erreur}", file=sys.stderr)
        return 2

    mesures, synthese = executer(manifeste)

    args.sortie.mkdir(parents=True, exist_ok=True)
    (args.sortie / "rapport.md").write_text(
        generer_markdown(manifeste, mesures, synthese), encoding="utf-8"
    )
    (args.sortie / "rapport.json").write_text(
        json.dumps(generer_json(manifeste, mesures, synthese), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(
        f"{len(mesures)} volontaire(s) — rappel union moyen "
        f"{synthese.rappel_union_moyen:.0%} — verdict : {synthese.verdict.upper()}"
    )
    print(f"Rapports écrits dans {args.sortie}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
