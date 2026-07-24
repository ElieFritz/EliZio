from app.moteurs import MoteurSimule, ResultatBrut
from tests.conftest import compte_pret_au_scan, lancer_scan


def test_flux_complet_scan_et_qualification(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [
        ResultatBrut(url="https://blog.example/article", titre="Un article"),
        ResultatBrut(url="https://www.blog.example/article/"),  # doublon normalisé
        ResultatBrut(url="https://instagram.com/profil-copie"),
    ]

    reponse = lancer_scan(client, entetes, nouveau_jeton())
    assert reponse.status_code == 201
    donnees = reponse.json()
    assert donnees["mode_actuel"] == "veille"
    assert len(donnees["correspondances"]) == 2  # dédoublonnage
    gravites = {c["domaine"]: c["gravite"] for c in donnees["correspondances"]}
    assert gravites["instagram.com"] == "surveiller"
    # Le doute ne classe jamais en bénin (garde-fou de qualification).
    assert gravites["blog.example"] == "surveiller"
    assert all(c["apercu_floute"] for c in donnees["correspondances"])


def test_bascule_urgence_automatique_sur_critique(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [ResultatBrut(url="https://xxx-leaks.example/page")]

    reponse = lancer_scan(client, entetes, nouveau_jeton())
    assert reponse.status_code == 201
    assert reponse.json()["mode_actuel"] == "urgence"
    assert reponse.json()["correspondances"][0]["gravite"] == "critique"

    profil = client.get("/comptes/moi", headers=entetes).json()
    assert profil["mode_actuel"] == "urgence"


def test_detection_de_nouveaute_entre_scans(client):
    entetes, nouveau_jeton = compte_pret_au_scan(client)
    MoteurSimule.resultats = [ResultatBrut(url="https://blog.example/a")]
    lancer_scan(client, entetes, nouveau_jeton())

    # Mode Urgence pour lever le quota du plan gratuit sur le second scan.
    client.post("/urgence/activer", headers=entetes)
    MoteurSimule.resultats = [
        ResultatBrut(url="https://blog.example/a"),  # déjà connue
        ResultatBrut(url="https://autre.example/b"),  # nouveauté
    ]
    lancer_scan(client, entetes, nouveau_jeton())

    correspondances = client.get("/correspondances", headers=entetes).json()
    assert len(correspondances) == 2  # pas de doublon inter-scans


def test_protocole_urgence_et_retour_en_veille(client):
    entetes, _ = compte_pret_au_scan(client)
    reponse = client.post("/urgence/activer", headers=entetes)
    protocole = reponse.json()["protocole"]
    assert [e["etape"] for e in protocole] == [1, 2, 3, 4, 5]
    assert protocole[0]["titre"] == "Respire."

    reponse = client.post("/urgence/terminer", headers=entetes)
    assert reponse.json()["mode_actuel"] == "veille"
