# liZio

*Ton visage t'appartient.*

Application mobile de protection et de reprise de contrôle sur son image en ligne : détection des usages non consentis de son visage (reverse image search multi-moteurs), qualification automatique de la gravité, dossier de preuve horodaté, protocole d'urgence guidé et moteur de retrait.

Marché initial : Cameroun, puis Côte d'Ivoire, Sénégal, Gabon, RDC.

## Les trois lois

Le produit repose sur trois règles non négociables, testées automatiquement en CI :

1. **On ne cherche que son propre visage** — toute recherche exige une capture live validée contre le gabarit enrôlé du titulaire du compte.
2. **On n'indexe jamais de visages tiers** — aucune base de gabarits faciaux maison, uniquement des index publics tiers.
3. **La biométrie ne quitte pas l'appareil en clair** — l'embedding est calculé et chiffré sur le téléphone ; le serveur ne voit jamais d'image.

## Organisation

| Dossier | Contenu |
|---|---|
| [docs/](docs/) | Cahiers des charges (produit, [UI/UX](docs/cahier-des-charges-ui-ux.md)), [business plan](docs/business-plan.md), documents du Lot 0 |
| [lot0/](lot0/) | Harnais de validation de faisabilité : mesure du taux de rappel des moteurs |
| [backend/](backend/) | API FastAPI — orchestrateur de recherche, qualification, dossiers de preuve |
| [mobile/](mobile/) | Application Flutter (Android puis iOS) |

## Démarrage rapide

**Backend** — Python ≥ 3.12 :

```sh
cd backend
pip install -e .[dev]
LIZIO_ENVIRONNEMENT=dev uvicorn app.main:app --reload
pytest
```

**Mobile** — Flutter ≥ 3.38 :

```sh
cd mobile
flutter pub get
flutter run
```

## Statut

- **Lot 0** — harnais de mesure prêt ([lot0/](lot0/)), documents d'étude rédigés ([docs/lot0/](docs/lot0/)). L'étude terrain (30 volontaires, juriste, clés API) reste **bloquante** avant tout lancement.
- **Lots 1 & 2 (backend)** — implémentés et testés : compte OTP, enrôlement/titularité (jeton 5 min à usage unique), scan multi-moteurs avec qualification automatique, Mode Urgence (quotas levés), dossiers de preuve SHA-256, score de vulnérabilité, paiement mobile money (simulé), veille continue, alertes, moteur de retrait (relances J+7/J+21), hash NCII, quêtes, parrainage et plan Famille.
- **Lots 1 & 2 (mobile)** — design system « chambre noire » ([docs/cahier-des-charges-ui-ux.md](docs/cahier-des-charges-ui-ux.md)) : sombre d'abord, tokens chimiques, grain argentique, safelight qui respire (éteint en urgence), Révélation 720 ms, cartes Tirage claires flottant dans le noir, cadran de vulnérabilité coloré par niveau. Parcours complet : onboarding (promesse → pacte → téléphone/OTP → enrôlement → premier scan offert), LE scan (dégradé Faisceau, familles de sources allumées sur réponses réelles, compteur de portée, pastilles nominatives), planche-contact, actions signaler/surveiller/ignorer, quêtes, plans (jamais en urgence), couloir d'urgence câblé sur l'API, mode démo sans backend. Restent : polices embarquées (Bricolage/Public Sans/JetBrains Mono), flux caméra/liveness réel, animations Rive, paiement in-app.
