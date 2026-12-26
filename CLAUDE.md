# liZio — Guide projet

Application mobile de protection et de reprise de contrôle sur son image en ligne (marché initial : Cameroun, puis CEMAC/UEMOA). Le document de référence est [docs/cahier-des-charges.md](docs/cahier-des-charges.md) — le lire avant toute décision produit ou architecture.

## Les trois lois — contraintes techniques absolues

Toute contribution doit respecter ces trois règles. Elles priment sur toute autre considération et sont couvertes par la suite de tests d'intégrité (`backend/tests/test_trois_lois.py`), exécutée à chaque build CI.

1. **On ne cherche que son propre visage.** Aucun endpoint, aucun chemin de code ne doit accepter une image de recherche qui ne provienne pas du flux de capture live validé contre le gabarit enrôlé. Pas d'import galerie, pas d'upload, pas d'URL, pas d'API publique de recherche.
2. **On n'indexe jamais de visages tiers.** Aucune base de gabarits faciaux issue de collecte automatisée. Uniquement des index publics tiers et des mécanismes de signalement existants.
3. **La biométrie ne quitte pas l'appareil en clair.** L'embedding facial est calculé sur le téléphone et chiffré (clé Keystore/Secure Enclave) avant tout envoi. Le serveur ne voit jamais d'image de référence ni de vecteur en clair.

Corollaires : aucune table ne contient d'image (seule colonne binaire autorisée : `gabarits_biometriques.vecteur_chiffre`) ; aucun aperçu n'est mis en cache côté serveur ; l'API refuse toute recherche sans jeton de titularité valide (signé, 5 min, usage unique) — pas de mode dégradé, pas de mode admin.

Traduction technique de la Loi 1 : `POST /scans` est la **seule** route de toute l'API qui accepte une image (la capture du flux liveness), et uniquement avec le jeton de titularité ; l'image est tenue en mémoire le temps de la requête, jamais persistée. La veille programmée ne relance donc jamais de recherche par visage — elle re-vérifie les correspondances connues et cherche par nom/pseudonyme.

## Structure du dépôt

- `docs/` — cahier des charges et documentation projet ; `docs/lot0/` : protocole d'étude, guide d'entretiens, modèle de consentement.
- `lot0/` — harnais de validation de faisabilité (mesure du taux de rappel des moteurs de reverse image search). Refuse tout volontaire sans consentement daté ; les données d'étude (probes, manifestes réels, rapports) vivent hors du dépôt.
- `backend/` — API FastAPI (Python ≥ 3.12). `app/routeurs/` (endpoints), `app/services/` (métier : orchestrateur, qualification, plans/quotas, score, urgence, retrait, veille, paiement, quêtes, parrainage), `app/moteurs.py` (adaptateurs reverse image search), `app/modeles.py` (SQLAlchemy, §11), `app/securite.py` (JWT + jeton de titularité). Tests dans `backend/tests/`.
- `mobile/` — application Flutter (`lizio`), Android d'abord, iOS ensuite. `lib/theme/` (palette chambre noire, thèmes veille/urgence), `lib/etat/` (mode + état), `lib/ecrans/`, `lib/api/client_api.dart`.

## Fournisseurs externes (interfaces + simulés en dev)

SMS, push, paiement (CinetPay), qualification (heuristique par défaut, `LIZIO_FOURNISSEUR_QUALIFICATION=anthropic` pour l'agent LLM — modèle `claude-opus-4-8`, sorties structurées via `messages.parse`), moteurs de recherche (`LIZIO_MOTEURS_RECHERCHE=tineye,bing`). Le Mode Urgence lève TOUS les quotas (`services/plans.py`) : ne jamais introduire d'écran de paiement atteignable depuis ce parcours.

Secrets : hors `LIZIO_ENVIRONNEMENT=dev`, l'API refuse de démarrer sans `LIZIO_SECRET_JETONS` propre (≥ 32 caractères). Le webhook de paiement exige `LIZIO_SECRET_WEBHOOK_PAIEMENT` et l'en-tête `X-Signature` (HMAC-SHA256 hexadécimal du corps brut) ; sans secret, il refuse tout.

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
LIZIO_ENVIRONNEMENT=dev uvicorn app.main:app --reload   # serveur de dev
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
- UI : le design est normé par [docs/cahier-des-charges-ui-ux.md](docs/cahier-des-charges-ui-ux.md) (« la chambre noire », qui supersède les §5–6 du cahier des charges) : sombre d'abord, tokens à sémantique chimique (`chambre`, `bac`, `tirage`, `faisceau`, `safelight`, `fixateur`, `surexposition`), le rouge `--surexposition` réservé à la gravité critique, la Révélation comme seule animation d'effort, aucun rebond, aucune fausse progression.

## Points de vigilance

- Le nom produit est **liZio**, partout (le dépôt s'appelle EliZio, le package Flutter `lizio`). L'ancien nom « Vizo » ne doit réapparaître nulle part.
- Le Lot 0 (validation du taux de rappel des moteurs de reverse image search) est bloquant avant tout développement applicatif majeur (§14).
- Les aspects juridiques (loi camerounaise n° 2024/017, APDP, biométrie) exigent une validation par un juriste avant lancement (§12).
