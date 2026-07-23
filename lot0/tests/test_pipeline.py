import textwrap

import pytest

from lot0.__main__ import main
from lot0.execution import executer
from lot0.manifeste import ErreurConsentement, charger_manifeste
from lot0.rapport import generer_json, generer_markdown


def _ecrire_manifeste(tmp_path, consentement="true"):
    chemin = tmp_path / "manifeste.yaml"
    chemin.write_text(
        textwrap.dedent(
            f"""
            etude: "test"
            moteurs:
              simule:
                resultats:
                  v01:
                    - https://reseau.example/profil/v01
                    - https://inconnu.example/page
            volontaires:
              - id: v01
                consentement: {consentement}
                consentement_date: 2026-07-24
                phototype_monk: 8
                verite_terrain:
                  - reseau.example/profil/v01
                  - blog.example
            """
        ),
        encoding="utf-8",
    )
    return chemin


def test_refus_sans_consentement(tmp_path):
    with pytest.raises(ErreurConsentement):
        charger_manifeste(_ecrire_manifeste(tmp_path, consentement="false"))


def test_pipeline_complet(tmp_path):
    manifeste = charger_manifeste(_ecrire_manifeste(tmp_path))
    mesures, synthese = executer(manifeste)

    assert len(mesures) == 1
    assert mesures[0].rappel_union == 0.5
    assert mesures[0].hors_verite_union == 1
    assert synthese.verdict == "go"  # 0.5 >= seuil_go par défaut (0.40)

    markdown = generer_markdown(manifeste, mesures, synthese)
    assert "GO" in markdown
    assert "v01" in markdown

    donnees = generer_json(manifeste, mesures, synthese)
    assert donnees["verdict"] == "go"
    assert donnees["volontaires"][0]["rappel_union"] == 0.5


def test_cli_ecrit_les_rapports(tmp_path, capsys):
    code = main([str(_ecrire_manifeste(tmp_path)), "--sortie", str(tmp_path / "rapports")])
    assert code == 0
    assert (tmp_path / "rapports" / "rapport.md").exists()
    assert (tmp_path / "rapports" / "rapport.json").exists()
    assert "verdict : GO" in capsys.readouterr().out


def test_cli_refuse_sans_consentement(tmp_path, capsys):
    code = main(
        [
            str(_ecrire_manifeste(tmp_path, consentement="false")),
            "--sortie",
            str(tmp_path / "rapports"),
        ]
    )
    assert code == 2
    assert "REFUS" in capsys.readouterr().err
    assert not (tmp_path / "rapports").exists()
