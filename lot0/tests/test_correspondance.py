from lot0.correspondance import apparier, normaliser_url


def test_normaliser_url():
    assert normaliser_url("HTTPS://WWW.Site.com/Page/?a=1#b") == "site.com/page"
    assert normaliser_url("site.com") == "site.com"
    assert normaliser_url("http://blog.example/") == "blog.example"
    assert normaliser_url("  https://a.example/x  ") == "a.example/x"


def test_apparier_url_exacte_et_domaine():
    resultats = [
        "https://www.reseau.example/profil/ada?ref=abc",
        "https://autre.example/page",
    ]
    verite = ["reseau.example/profil/ada", "blog.example"]
    appariement = apparier(resultats, verite)
    assert appariement.trouvees == {"reseau.example/profil/ada"}
    assert appariement.manquees == {"blog.example"}
    assert appariement.rappel == 0.5
    assert appariement.hors_verite == ["autre.example/page"]


def test_apparier_entree_domaine_couvre_tout_le_domaine():
    appariement = apparier(
        ["https://blog.example/post/1", "https://blog.example/post/2"],
        ["blog.example"],
    )
    assert appariement.rappel == 1.0
    assert appariement.hors_verite == []


def test_apparier_sans_resultats():
    appariement = apparier([], ["blog.example"])
    assert appariement.rappel == 0.0
    assert appariement.manquees == {"blog.example"}
