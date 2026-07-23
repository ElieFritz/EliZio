# Lot 0 — harnais de mesure du taux de rappel

Outil de validation de faisabilité du cahier des charges (§14, **bloquant**) : sur « même visage, photo différente », quelle part des diffusions publiques connues les moteurs de reverse image search retrouvent-ils réellement ?

Le protocole complet (recrutement, consentement, critères go/no-go) est dans [docs/lot0/protocole.md](../docs/lot0/protocole.md).

## Installation

```sh
cd lot0
pip install -e .[dev]
pytest                       # vérification du pipeline (moteur simulé)
```

## Utilisation

```sh
# Répétition à blanc avec le moteur simulé :
python -m lot0 exemples/manifeste.exemple.yaml --sortie rapports

# Étude réelle : copier le manifeste HORS du dépôt, le remplir, exporter les clés :
python -m lot0 C:/etude-lot0/manifeste.yaml --sortie C:/etude-lot0/rapports
```

Le manifeste décrit l'étude : volontaires (consentement daté obligatoire — l'outil refuse de démarrer sinon), photo requête (`probe`), vérité terrain (URLs publiques connues), phototype Monk pour la mesure d'équité, et moteurs activés. Voir [exemples/manifeste.exemple.yaml](exemples/manifeste.exemple.yaml).

Sorties : `rapport.md` (lisible, verdict go / pivot / no-go) et `rapport.json` (exploitable).

## Moteurs

| Nom | API | Clé | Particularité |
|---|---|---|---|
| `simule` | — | — | Rejoue des résultats du manifeste (tests, répétitions) |
| `tineye` | TinEye REST | `TINEYE_API_KEY` | Upload direct de la probe |
| `bing` | Bing Visual Search | `BING_API_KEY` | Upload direct, actions `PagesIncluding` |
| `lens` | Google Lens via SerpAPI | `SERPAPI_API_KEY` | Exige `probe_url` (URL signée privée) |

Les formats de réponse des API tierces sont à revalider contre leur documentation au moment de souscrire — les adaptateurs isolent ce risque dans un fichier chacun.

## Règles d'éthique de l'étude

- **Consentement écrit daté avant toute requête** — vérifié par l'outil, pas seulement par le protocole.
- Les probes ne sont jamais publiées ; pour `lens`, utiliser une URL signée privée à durée courte.
- Toutes les images et manifestes de l'étude vivent **hors du dépôt** et sont supprimés à J+30 après la fin de l'étude.
- Les conditions d'utilisation des API tierces doivent être revues par le juriste avant l'étude réelle (§17.2 du cahier des charges).
