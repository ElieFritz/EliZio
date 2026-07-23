# Lot 0 — Protocole de validation de faisabilité

Le cahier des charges (§14) fait du Lot 0 un préalable **bloquant** : si les index publics ne retrouvent pas « même visage, photo différente » à un taux suffisant, le produit ne tient pas sur la recherche par visage et doit être repositionné avant d'écrire l'application. Ce protocole couvre les trois composantes du Lot 0 : l'étude de rappel, les entretiens utilisateurs et le cadrage juridique.

Durée cible : 3 semaines.

---

## 1. Étude de rappel — la question centrale

### 1.1 Question mesurée

Pour un volontaire dont on connaît des diffusions publiques (vérité terrain), quelle part de ces diffusions les moteurs retrouvent-ils quand on les interroge avec **une photo différente** du même visage (la probe) ?

### 1.2 Métriques

- **Rappel par moteur** : part de la vérité terrain retrouvée par chaque moteur seul.
- **Rappel union** (la métrique de décision) : part retrouvée par au moins un moteur — c'est ce que verrait l'utilisateur de liZio, qui agrège les sources.
- **Équité par carnation** : rappel union moyen par tranche de l'échelle Monk (1–3 / 4–7 / 8–10). Un écart marqué est un signal d'iniquité des index à documenter dans l'analyse d'impact (§17.5 du cahier des charges) et un critère de choix des moteurs.
- **Découvertes hors vérité terrain** : URLs retournées que le volontaire ne connaissait pas — à revoir manuellement avec lui (faux positif ou diffusion réelle inconnue, précisément ce que le produit doit savoir trouver).

### 1.3 Critères de décision

| Rappel union moyen | Verdict | Conséquence |
|---|---|---|
| ≥ 40 % | **Go** | Le Lot 1 démarre tel que spécifié |
| 20 – 40 % | **Pivot** | Recentrage sur la veille par nom et le moteur de retrait ; recherche par visage en complément best-effort, présentée comme telle |
| < 20 % | **No-go** | Ne pas construire le produit autour de la recherche par visage (§16, risque critique) |

Ces seuils sont des propositions à confirmer en comité avant le lancement de l'étude — ils doivent être **figés avant** de voir les premiers résultats, pas ajustés après.

### 1.4 Échantillon

30 volontaires, recrutés pour refléter la cible :

- 18–35 ans majoritairement, au moins 60 % de femmes (cible primaire du produit) ;
- diversité de carnation : viser au moins 8 volontaires par tranche Monk (1–3, 4–7, 8–10) — l'équité est une mesure de premier rang, pas une variable d'ajustement ;
- au moins 15 volontaires avec une présence en ligne « ordinaire » (quelques profils sociaux) et quelques profils très exposés (créateurs de contenu, personnalités locales) pour borner les deux extrêmes.

### 1.5 Déroulé par volontaire

1. **Consentement** : signature du formulaire ([consentement-modele.md](consentement-modele.md)) daté. Sans lui, le harnais refuse de démarrer — c'est vérifié par le code, pas seulement par le protocole.
2. **Inventaire de la vérité terrain** : avec le volontaire, lister 3 à 10 URLs publiques où des photos de lui existent (profils sociaux publics, presse, site d'employeur, blog…). Noter pour chacune si la photo y est identique ou différente de la probe.
3. **Capture de la probe** : un selfie récent, **jamais publié**, dans des conditions réalistes (lumière naturelle, téléphone du volontaire). Une seconde probe en conditions dégradées (intérieur, angle différent) si le temps le permet, pour mesurer la sensibilité.
4. **Exécution** : remplir le manifeste (hors dépôt), lancer `python -m lot0 manifeste.yaml`.
5. **Revue des découvertes** : passer les URLs « hors vérité terrain » avec le volontaire, classer vrai/faux positif.
6. **Restitution** : le volontaire reçoit ses résultats — c'est la contrepartie de sa participation.

### 1.6 Règles de protection des volontaires

- Les probes, manifestes et rapports nominatifs vivent **hors du dépôt git**, sur un stockage chiffré, et sont supprimés à J+30 après la fin de l'étude.
- Pour les moteurs exigeant une image hébergée (Lens via SerpAPI), la probe est servie par URL signée privée à durée courte, jamais un hébergement public.
- Droit de retrait à tout moment : les données du volontaire sont supprimées immédiatement et ses mesures exclues du rapport.
- Le rapport final agrégé ne contient aucun identifiant réel (pseudonymes v01…v30).

### 1.7 Outillage

Le harnais est dans [lot0/](../../lot0/) : manifeste YAML → moteurs (TinEye, Bing, Lens, simulé) → appariement à la vérité terrain → rapport go/pivot/no-go. Faire une répétition à blanc complète avec le moteur `simule` avant le premier volontaire réel.

---

## 2. Entretiens utilisateurs

10 entretiens semi-directifs de 45 minutes sur la cible primaire — guide et grille d'analyse dans [entretiens.md](entretiens.md). Objectif : valider le besoin, le vocabulaire (les trois lois sont-elles comprises et crues ?), la sensibilité prix, et la stigmatisation à l'usage.

---

## 3. Cadrage juridique

À instruire avec un juriste spécialisé en protection des données au Cameroun, en parallèle de l'étude :

1. Régime applicable à l'étude elle-même (loi n° 2024/017) : le traitement biométrique de 30 volontaires consentants nécessite-t-il une formalité APDP préalable ?
2. Licéité de l'usage des API tierces (TinEye, Bing, SerpAPI) pour ce cas d'usage — conditions d'utilisation et clauses de sous-traitance.
3. Pré-cadrage de l'analyse d'impact du produit (elle sera exigée avant le lancement, autant la commencer sur les données réelles de l'étude).

---

## 4. Livrables du Lot 0

| Livrable | Forme |
|---|---|
| Rapport de rappel | `rapport.md` + `rapport.json` du harnais, verdict go/pivot/no-go |
| Synthèse des entretiens | Grille d'analyse remplie + 1 page de conclusions |
| Avis juridique de cadrage | Note du juriste |
| Décision | Go / pivot / no-go documenté, signé par le porteur du projet |
