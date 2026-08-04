# liZio — Business plan

**Document de conception · v0.1 · Juillet 2026**

Ce document sert à *concevoir* le business plan : chaque section est pré-remplie avec ce que le [cahier des charges](cahier-des-charges.md) et le [cahier UI/UX](cahier-des-charges-ui-ux.md) établissent déjà, les chiffres du modèle financier sont **paramétriques** (chaque hypothèse est nommée, isolée et remplaçable par une donnée de terrain), et les trous à combler sont marqués **[À VALIDER]**. Quand le Lot 0 et les entretiens auront livré leurs données, ce document devient le business plan présentable.

> **Règle de rédaction** : aucun chiffre « décoratif ». Un chiffre est soit issu du produit (grille tarifaire, quotas), soit une hypothèse de travail explicitement marquée `H*`, soit un `[À VALIDER]` avec sa source à aller chercher.

---

## 1. Résumé exécutif

**liZio** (*« Ton visage t'appartient »*) est une application mobile de protection de l'image en ligne pour le marché camerounais, puis CEMAC/UEMOA. Elle permet à une personne de découvrir où son visage circule sur les surfaces publiques d'internet (recherche d'image inversée multi-moteurs + veille par nom), de qualifier automatiquement la gravité de chaque découverte, de constituer des dossiers de preuve horodatés recevables, et de faire retirer les contenus non consentis — avec un protocole d'urgence gratuit à vie pour les situations de crise (images intimes, usurpation, deepfakes).

Trois faits structurent l'opportunité :

1. **Le problème explose et n'a pas de réponse locale.** Cyberviolence, faux profils, revenge porn et deepfakes frappent une population jeune, urbaine et massivement exposée sur les réseaux — sans aucun outil adapté (langue, paiement, droit local, prix).
2. **La fenêtre réglementaire est ouverte.** La loi camerounaise n° 2024/017 sur la protection des données crée à la fois l'obligation de conformité et la légitimité du sujet dans le débat public.
3. **La différenciation est éthique et défendable.** Les « trois lois » (on ne cherche que son propre visage · on n'indexe jamais de visages tiers · la biométrie ne quitte pas l'appareil en clair) sont testées en CI. Elles rendent le produit inattaquable là où les moteurs de recherche faciale occidentaux (PimEyes et consorts) sont attaqués — et elles sont la barrière à l'entrée morale que la presse et les associations peuvent défendre.

**Modèle** : freemium (1 scan/mois gratuit, Mode Urgence gratuit à vie) + abonnements 2 500–15 000 FCFA/mois payables en Mobile Money + actes uniques (scan à l'unité, dossier d'urgence) + canal B2B2C (banques, assureurs, télécoms) en marque blanche.

**Demande** : `[À VALIDER]` — montant de pré-amorçage à calibrer sur le budget détaillé (§10), pour une piste de 18 mois couvrant les Lots 0 à 4 (lancement public Cameroun).

---

## 2. Le problème

- **Pour la cible primaire (18–35 ans, urbains, majorité féminine)** : des photos republiées sans consentement, des faux comptes qui escroquent leurs contacts, des images intimes diffusées après une rupture, des deepfakes. La découverte est presque toujours *tardive* (par un tiers) et la réaction *improvisée* (capture d'écran, signalement isolé, honte, silence).
- **Pour la cible secondaire (dirigeants, personnalités, professions exposées)** : usurpation d'identité active, atteinte à la réputation, chantage.
- **Ce qui manque aujourd'hui** : (a) savoir *où* on apparaît — la recherche manuelle ne couvre rien ; (b) une preuve *recevable* — la capture d'écran simple est contestable ; (c) un chemin de retrait — les formulaires des plateformes sont illisibles et en anglais ; (d) un accompagnement de crise qui ne juge pas et ne monnaye pas la détresse.
- **Substituts actuels** : recherche Google manuelle, demander à un « cousin qui s'y connaît », associations d'aide (sans outillage), silence. Aucun ne couvre la chaîne détection → preuve → retrait.

`[À VALIDER — Lot 0 entretiens]` : fréquence vécue des incidents dans la cible, vocabulaire employé, déclencheurs de paiement. Grille dans [docs/lot0/entretiens.md](lot0/entretiens.md).

---

## 3. La solution et sa différenciation

### 3.1 Le produit (construit — Lots 1 & 2 implémentés)

| Chaîne de valeur | Fonction |
|---|---|
| **Détecter** | Scan multi-moteurs sur capture live vérifiée (jeton de titularité), veille continue, veille nom & pseudonymes |
| **Comprendre** | Qualification automatique par agent LLM : gravité, type, action recommandée, justification en une phrase |
| **Prouver** | Dossier horodaté SHA-256, rendu forensique (mono, hash, URL), exportable vers un avocat |
| **Retirer** | Signalements générés par plateforme, suivi d'état, relances J+7/J+21, hash NCII contre la rediffusion |
| **Prévenir** | Score de vulnérabilité 0–100 actionnable, quêtes de protection, veille programmée |
| **Secourir** | Mode Urgence : protocole 5 étapes, gratuit à vie, tous quotas levés, zéro paywall |

### 3.2 Pourquoi nous et pas un autre

| Acteur | Ce qu'il fait | Pourquoi liZio gagne localement |
|---|---|---|
| PimEyes, FaceCheck.ID | Moteurs de recherche faciale ouverts — on peut y chercher *n'importe qui* | Éthiquement inverses (outils de traque), en dollars, sans retrait, sans preuve, juridiquement attaqués. liZio est leur antithèse : self-only, testé en CI |
| Services de réputation occidentaux (BrandYourself…) | Nettoyage de réputation pour cadres | Prix en centaines de $/mois, pas de Mobile Money, pas de droit OHADA/camerounais, pas de visage |
| Associations locales anti-cyberviolence | Accompagnement humain | Pas d'outillage technique — partenaires naturels, pas concurrents (accès gratuit bénéficiaires prévu) |
| Plateformes elles-mêmes (signalement natif) | Formulaires de retrait | Fragmentés, sans détection, sans preuve, sans suivi |

**La case « protection de l'image en Afrique francophone, mobile-first, MoMo-first, droit local » est vide.** C'est l'espace.

### 3.3 Barrières à l'entrée construites

1. Les trois lois testées en CI + la marque « chambre noire » : une position éthique *vérifiable*, difficile à copier sans renoncer au modèle de traque qui fait vivre les concurrents.
2. L'ancrage local : loi n° 2024/017, APDP, ANTIC visibles dans le produit ; partenariats associatifs ; paiement MoMo natif avec grâce de 72 h.
3. La donnée d'efficacité : taux de retrait obtenu et délais par plateforme — un actif cumulatif qu'aucun entrant ne possède au jour 1.

---

## 4. Marché

Méthode : entonnoir TAM → SAM → SOM, chaque étage étant un paramètre sourçable.

| Étage | Définition | Valeur | Source |
|---|---|---|---|
| Population Cameroun | — | ≈ 28 M | `[À SOURCER — INS/Banque mondiale]` |
| Utilisateurs de smartphones | pénétration × population | `[À SOURCER — GSMA Intelligence]` | |
| **TAM Cameroun** | 15–45 ans avec smartphone et présence sociale active | `[À CALCULER]` | |
| **SAM** | TAM × urbains × capacité de paiement MoMo régulière | `[À CALCULER]` | |
| **SOM 3 ans** | SAM × part atteignable par nos canaux (H9) | dérivé du §7 | |
| Extension CEMAC/UEMOA | Côte d'Ivoire, Sénégal, Gabon, RDC — mêmes rails MoMo/OM | multiplie le TAM ×4 à ×6 | `[À SOURCER]` |

Signaux de demande à documenter en annexe : volume de recherche des requêtes type (« faux compte Facebook que faire », « photo publiée sans mon accord ») `[À SOURCER — Google Trends]`, statistiques ANTIC sur la cybercriminalité `[À SOURCER]`, couverture presse des affaires de revenge porn au Cameroun `[À COMPILER]`.

---

## 5. Cibles

| Persona | Situation | Douleur | Disposition à payer |
|---|---|---|---|
| **« Aïcha », 24 ans, étudiante-vendeuse Instagram** | Très exposée, revenus MoMo irréguliers | Faux comptes qui arnaquent ses clientes ; photos détournées | Scan à l'unité, Essentiel par à-coups |
| **« Clarisse », 31 ans, cadre bancaire** | Réputation professionnelle | Usurpation, photos anciennes compromettantes | Protection en annuel ; cible du canal B2B2C employeur |
| **« Le père de famille »**, 45 ans | Protège sa fille de 19 ans | Peur du revenge porn, impuissance | **Plan Famille — le levier culturel n° 1** (« protéger sa sœur, sa fille » > se protéger soi) |
| **« Le dirigeant »**, 50+ | Personnalité publique | Deepfakes, chantage | Protection + dossier avocat ; faible volume, fort ARPU, prescripteur |

---

## 6. Modèle de revenus

### 6.1 Grille (Cameroun — indexée par pays sur la parité de pouvoir d'achat)

| Offre | Prix | Rôle dans le modèle |
|---|---|---|
| **Gratuit** | 0 | Acquisition (curiosité) + preuve de valeur : 1 scan complet/mois, résultats **jamais** floutés commercialement, Mode Urgence illimité à vie |
| **Essentiel** | 2 500 FCFA/mois | Le volume : veille hebdo, alertes, 3 dossiers/mois |
| **Protection** | 7 500 FCFA/mois | La marge : veille quotidienne, retraits et dossiers illimités, veille nom |
| **Famille** | 15 000 FCFA/mois | Le levier culturel : 5 profils sous Protection |
| **Dossier d'urgence** | 10 000 FCFA (acte unique) | Monétisation *post*-crise — jamais exigé pendant |
| **Scan à l'unité** | 100–200 FCFA `H1` | Revenus irréguliers : on paie ce qu'on peut, quand on peut (UI/UX §20.2) |
| Annuel | −25 % | Trésorerie + rétention |

**Lignes rouges (constitutives de la marque, non négociables)** : le Mode Urgence est gratuit à vie ; aucun floutage payant des résultats ; le paywall porte sur la fréquence de veille et le volume de retraits, jamais sur la visibilité.

### 6.2 Canal B2B2C (Lot 5 — F3.3)

Marque blanche pour banques, assureurs et opérateurs télécoms en service à valeur ajoutée sur leurs offres premium. Modèle : redevance par utilisateur actif/mois `H2 : 500–1 500 FCFA` négociée volume, ou licence forfaitaire. C'est le canal qui court-circuite la stigmatisation (« ma banque me protège » s'assume mieux que « j'ai peur pour mes photos ») et le CAC le plus bas. `[À VALIDER — 2 lettres d'intention avant la levée]`.

---

## 7. Modèle financier paramétrique

### 7.1 Hypothèses de travail (toutes remplaçables)

| # | Hypothèse | Valeur de travail | Sera remplacée par |
|---|---|---|---|
| H1 | Prix scan à l'unité | 150 FCFA | Test de prix in-app |
| H3 | Conversion gratuit → payant | **5 %** (cible cahier : 4–7 %) | Cohortes réelles |
| H4 | Mix payants essentiel/protection/famille | 70 / 25 / 5 % | Cohortes réelles |
| H5 | ARPU payant pondéré (dérivé H4) | ≈ **4 375 FCFA/mois** | Facturation réelle |
| H6 | Churn mensuel payants | 8 % | Cohortes (marché prépayé : churn élevé, réactivation forte) |
| H7 | Coût variable par scan (moteurs + LLM) | 100–250 FCFA | Contrats API + mesure. Ex. de dérivation : qualification LLM ≈ 1 appel/résultat × ~2 k tokens ≈ 15–20 FCFA/résultat ; moteurs : tarifs TinEye/Bing `[À NÉGOCIER]` |
| H8 | Frais d'encaissement MoMo/agrégateur | 3 % | Contrat CinetPay/Notch Pay |
| H9 | Inscrits fin d'année 1 / 2 / 3 | 20 k / 80 k / 250 k | Traction réelle — scénario central, borné bas/haut ±50 % |
| H10 | CAC pondéré (organique + associatif + payant) | 500 FCFA | Mesure par canal (§15 : coût d'acquisition par canal) |

### 7.2 Économie unitaire (au scénario central)

```
Revenu mensuel / payant (H5)                 ≈ 4 375 FCFA
  − frais d'encaissement 3 % (H8)            ≈  −131
  − coûts variables (4 scans/mois × H7=175)  ≈  −700
  = Marge de contribution / payant / mois    ≈ 3 544 FCFA  (~81 %)

CAC pondéré (H10)                              500 FCFA
Durée de vie (1/H6 = 12,5 mois)              → LTV ≈ 44 300 FCFA
LTV / CAC                                    ≈ 88   ← invraisemblablement haut :
   c'est le signe que H10 (CAC) est la variable la plus incertaine du modèle.
   Le modèle reste sain jusqu'à un CAC ≈ 15 000 FCFA (LTV/CAC ≥ 3).
```

Le coût du **gratuit** (1 scan/mois × H7) ≈ 175 FCFA/mois/utilisateur actif gratuit : c'est le vrai poste à surveiller — d'où les quotas, le cache différentiel et la négociation volume des API (§16 du cahier, risque « coût des API à l'échelle »).

### 7.3 Projection indicative à 3 ans (scénario central — à recalculer avec les données réelles)

| | Année 1 | Année 2 | Année 3 |
|---|---|---|---|
| Inscrits (fin) `H9` | 20 000 | 80 000 | 250 000 |
| Payants (fin) = inscrits × H3 | 1 000 | 4 000 | 12 500 |
| MRR (fin) = payants × H5 | ≈ 4,4 M FCFA | ≈ 17,5 M | ≈ 54,7 M |
| Revenu annuel (moyenne des bornes) | ≈ 26 M FCFA | ≈ 131 M | ≈ 433 M |
| + Actes uniques & B2B2C | `H2/H1 — non compté` | idem | idem |

Sensibilité de la conversion (H3) sur le MRR fin d'année 3 : 3 % → 32,8 M ; 5 % → 54,7 M ; 7 % → 76,6 M FCFA.

> Ces montants n'ont qu'un rôle : dimensionner l'équipe et la levée, et identifier les 3 variables qui commandent tout — **inscriptions (H9), conversion (H3), coût par scan (H7)**. Le reste est du second ordre.

---

## 8. Acquisition et croissance (cahier §8)

| Boucle | Mécanique | Coût | KPI |
|---|---|---|---|
| 1. Scan gratuit | Curiosité (« qu'est-ce qu'internet a de moi ? ») → résultats complets, jamais floutés | Coût variable H7 | Inscription → 1er résultat < 3 min |
| 2. Protéger un proche | Invitation famille → 1 mois de veille offert aux deux | 1 mois de marge | Part du canal parrainage |
| 3. Score partageable | Carte visuelle score/statut — **jamais** les correspondances | ~0 | K-factor |
| 4. Certificat de vigilance | Carte annuelle pour hauts scores, LinkedIn-compatible | ~0 | Reach dirigeants |

Canaux payants et organiques : contenu court éducatif (TikTok/Reels — l'offre francophone africaine sur le sujet est quasi nulle), partenariats associatifs (accès gratuit bénéficiaires = CAC, pas charité), établissements scolaires/universités, B2B2C. **Anti-patterns interdits** (constitutifs de marque) : notification anxiogène, urgence artificielle, compte à rebours, alerte sans détection réelle.

---

## 9. Feuille de route et jalons de dérisquage

| Lot | Contenu | Durée (cahier §14) | Jalon business |
|---|---|---|---|
| **0** | Taux de rappel réel (30 volontaires), 10 entretiens, cadrage juridique | 3 sem. | **Go/pivot/no-go produit** — harnais prêt ([lot0/](../lot0/)) |
| 1–2 | MVP + V1 | 14 sem. | **Fait** (backend + app implémentés) — reste liveness caméra, Rive, paiement réel |
| 3 | Bêta fermée 200 utilisateurs, calibration, audit sécurité | 4 sem. | Rétention M1, taux de scans aboutis, équité carnation validée |
| 4 | Lancement public Cameroun | 4 sem. | CAC réel par canal, conversion réelle (remplace H3/H10) |
| 5 | Deepfake, espace avocat, B2B2C, ouverture régionale | 10 sem. | 1er contrat B2B2C signé |

**Ce qui conditionne tout** : le Lot 0 (si le rappel des moteurs est trop faible → pivot veille-par-nom + retrait, le business plan se recalcule sur un produit sans recherche par visage) et la validation juridique APDP (§12 du cahier — bloquant avant lancement).

---

## 10. Structure de coûts

| Poste | Contenu | Estimation mensuelle |
|---|---|---|
| Équipe noyau | 2 dev (mobile/backend), 1 designer, 1 ops/support/communauté | `[À CALIBRER — grilles salariales locales]` |
| Prestations | Juriste APDP (ponctuel fort au départ), comptable, audit sécurité (Lot 3) | `[DEVIS]` |
| Infra | Hébergement (arbitrage souveraineté/latence avec le juriste), Sentry/monitoring | faible au départ |
| API tierces | Moteurs (TinEye/Bing), LLM, SMS, agrégateur paiement | variable — voir H7, quotas par plan |
| Marketing | Contenu court, partenariats associatifs, ASO | à piloter par CAC mesuré |

**Besoin de financement** : budget = (coûts fixes × 18 mois) + coussin variable indexé sur H9. `[À CALIBRER]` une fois les salaires et devis posés — le gabarit de calcul est ci-dessus. Utilisation type : ~55 % équipe, ~15 % marketing, ~15 % juridique/conformité/audit, ~15 % infra + API + réserve.

---

## 11. Risques (délibérément incluant les risques business — étend le §16 du cahier)

| Risque | Gravité | Atténuation |
|---|---|---|
| Rappel des moteurs insuffisant | Critique | Lot 0 bloquant ; pivot veille-nom + retrait déjà spécifié |
| Coût API à l'échelle > H7 | Élevé | Quotas par plan, cache différentiel, négociation volume, scan léger/complet |
| Conversion < 4 % | Élevé | Scan à l'unité (paiement à l'acte), B2B2C, plan Famille |
| Churn prépayé élevé | Moyen | Grâce 72 h, relance MoMo automatique, annuel −25 %, rapport mensuel |
| Non-conformité APDP | Critique | Juriste avant lancement, DPO, analyse d'impact |
| Détournement en outil de traque | Critique | Trois lois en CI, suspension automatique, communication proactive |
| Presse hostile / stigmatisation | Élevé | Positionnement prévention, caution associative, trois lois comme récit |
| Dépendance à un moteur | Élevé | Multi-sources dès le MVP |
| Équité reconnaissance faciale (peaux foncées) | Élevé ici | Seuils calibrés population cible, guidage lumière, mesure Lot 0 par tranche Monk |

---

## 12. Indicateurs de pilotage (cahier §15 — le tableau de bord du CA)

- **Produit** : délai inscription → 1er résultat (< 3 min), complétion enrôlement (> 75 %), faux positifs vérification (< 2 %), scans aboutis.
- **Vérité du produit** : **taux de retrait obtenu**, délai médian de retrait, dossiers utilisés en procédure.
- **Business** : conversion 4–7 %, rétention M3, ARPU, CAC par canal, part parrainage, MRR, marge de contribution.
- **Confiance** : tentatives de contournement, incidents, délai des demandes d'effacement.

---

## 13. Équipe et gouvernance

`[À COMPLÉTER]` — fondateur·s, rôles, comité consultatif visé : un profil juridique protection des données (Cameroun), un profil associatif cyberviolence, un profil paiement mobile. La crédibilité de l'équipe sur *ce* sujet (confiance, éthique, local) pèse plus qu'un CV tech.

---

## 14. Checklist de complétion (ce qui manque pour que ce document devienne LE business plan)

- [ ] Résultats du Lot 0 : rappel réel → confirme le produit ou déclenche le pivot
- [ ] 10 entretiens dépouillés : volonté de payer, canaux, stigmatisation
- [ ] Sourcer le marché : INS, GSMA, ANTIC, Google Trends (§4)
- [ ] Devis juriste APDP + arbitrage hébergement
- [ ] Contrats/tarifs API réels → remplace H7 ; agrégateur → H8
- [ ] Grille salariale locale → budget §10 → montant de la levée
- [ ] 2 lettres d'intention B2B2C `H2`
- [ ] Test de prix scan à l'unité `H1`
- [ ] Équipe et statuts (§13), répartition capitalistique
