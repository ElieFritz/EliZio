import pytest

from lot0.metriques import MesureVolontaire, synthetiser, tranche_monk


def _mesure(id_, union, monk=None, **rappels):
    return MesureVolontaire(
        volontaire_id=id_,
        phototype_monk=monk,
        rappel_par_moteur=rappels,
        rappel_union=union,
    )


def test_synthese_moyennes_et_verdict_go():
    mesures = [
        _mesure("v1", 0.5, monk=2, tineye=0.5),
        _mesure("v2", 0.7, monk=9, tineye=0.3, bing=0.7),
    ]
    synthese = synthetiser(mesures, seuil_go=0.4, seuil_pivot=0.2)
    assert synthese.rappel_union_moyen == pytest.approx(0.6)
    assert synthese.rappel_union_median == pytest.approx(0.6)
    assert synthese.rappel_moyen_par_moteur["tineye"] == pytest.approx(0.4)
    assert synthese.rappel_moyen_par_moteur["bing"] == pytest.approx(0.7)
    assert synthese.verdict == "go"
    assert synthese.rappel_par_tranche_monk["clair (Monk 1–3)"] == pytest.approx(0.5)
    assert synthese.rappel_par_tranche_monk["foncé (Monk 8–10)"] == pytest.approx(0.7)


def test_verdicts_pivot_et_no_go():
    assert synthetiser([_mesure("v", 0.3)], 0.4, 0.2).verdict == "pivot"
    assert synthetiser([_mesure("v", 0.1)], 0.4, 0.2).verdict == "no-go"


def test_tranches_monk():
    assert tranche_monk(None) == "non renseigné"
    assert tranche_monk(1) == "clair (Monk 1–3)"
    assert tranche_monk(5) == "intermédiaire (Monk 4–7)"
    assert tranche_monk(10) == "foncé (Monk 8–10)"


def test_synthese_vide_refusee():
    with pytest.raises(ValueError):
        synthetiser([], 0.4, 0.2)
