# liZio — Guide projet

Application mobile de protection et de reprise de contrôle sur son image en ligne (marché initial : Cameroun, puis CEMAC/UEMOA). Le document de référence est [docs/cahier-des-charges.md](docs/cahier-des-charges.md) — le lire avant toute décision produit ou architecture.

## Les trois lois — contraintes techniques absolues

Toute contribution doit respecter ces trois règles. Elles priment sur toute autre considération et sont couvertes par la suite de tests d'intégrité (`backend/tests/test_trois_lois.py`), exécutée à chaque build CI.

1. **On ne cherche que son propre visage.** Aucun endpoint, aucun chemin de code ne doit accepter une image de recherche qui ne provienne pas du flux de capture live validé contre le gabarit enrôlé. Pas d'import galerie, pas d'upload, pas d'URL, pas d'API publique de recherche.
2. **On n'indexe jamais de visages tiers.** Aucune base de gabarits faciaux issue de collecte automatisée. Uniquement des index publics tiers et des mécanismes de signalement existants.
3. **La biométrie ne quitte pas l'appareil en clair.** L'embedding facial est calculé sur le téléphone et chiffré (clé Keystore/Secure Enclave) avant tout envoi. Le serveur ne voit jamais d'image de référence ni de vecteur en clair.

Corollaires : aucune table ne contient d'image ; aucun aperçu n'est mis en cache côté serveur ; l'API refuse toute recherche sans jeton de titularité valide (signé, 5 min, usage unique) — pas de mode dégradé, pas de mode admin.

## Structure du dépôt

- `docs/` — cahier des charges et documentation projet ; `docs/lot0/` : protocole d'étude, guide d'entretiens, modèle de consentement.
- `lot0/` — harnais de validation de faisabilité (mesure du taux de rappel des moteurs de reverse image search). Refuse tout volontaire sans consentement daté ; les données d'étude (probes, manifestes réels, rapports) vivent hors du dépôt.
- `backend/` — API FastAPI (Python ≥ 3.12). Code dans `backend/app/`, tests dans `backend/tests/`.
- `mobile/` — application Flutter (`lizio`), Android d'abord, iOS ensuite.

## Commandes

Lot 0 (depuis `lot0/`) :

```
pip install -e .[dev]
pytest                     # pipeline vérifié avec le moteur simulé
python -m lot0 exemples/manifeste.exemple.yaml   # répétition à blanc
```

Backend (depuis `backend/`) :

```
pip install -e .[dev]      # installation
pytest                     # tests (inclut les tests d'intégrité des trois lois)
ruff check app tests       # lint
uvicorn app.main:app --reload   # serveur de dev
```

Mobile (depuis `mobile/`) :

```
flutter pub get
flutter analyze
flutter test
flutter run
```

## Conventions

- Langue du domaine : le vocabulaire métier est en français (`gabarit`, `correspondance`, `dossier_preuve`, `gravite`…) — suivre le modèle de données du cahier des charges (§11).
- Niveaux de gravité : `benin | surveiller | preoccupant | critique`. En cas de doute entre deux niveaux, toujours retenir le plus grave.
- Mode Urgence : aucun paywall, aucune animation, aucune gamification ne doit être atteignable depuis ce parcours.
- UI : palette, typographie et motion sont normées au §5–6 du cahier des charges. Le rouge (`--alerte #C4443C`) est réservé à la gravité critique.

## Points de vigilance

- Le nom produit est **liZio**, partout (le dépôt s'appelle EliZio, le package Flutter `lizio`). L'ancien nom « Vizo » ne doit réapparaître nulle part.
- Le Lot 0 (validation du taux de rappel des moteurs de reverse image search) est bloquant avant tout développement applicatif majeur (§14).
- Les aspects juridiques (loi camerounaise n° 2024/017, APDP, biométrie) exigent une validation par un juriste avant lancement (§12).
