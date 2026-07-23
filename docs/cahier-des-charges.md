# liZio — Cahier des charges technique pour réalisation

**Version 1.0 — Juillet 2026**
Application mobile de protection et de reprise de contrôle sur son image en ligne.

---

## 0. Fiche projet

| | |
|---|---|
| **Nom retenu** | **liZio** |
| **Baseline** | *Ton visage t'appartient.* |
| **Catégorie** | Sécurité numérique personnelle / protection de la réputation |
| **Plateformes** | Android d'abord, iOS en second (parc mobile CEMAC) |
| **Marché initial** | Cameroun → Côte d'Ivoire, Sénégal, Gabon, RDC |
| **Cible primaire** | 18–35 ans, urbains, forte exposition sociale, majorité féminine |
| **Cible secondaire** | Dirigeants, personnalités publiques, professions exposées |
| **Modèle** | Freemium + abonnement + acte unique |

**Pourquoi « liZio »** : dérivé de « vision et lecture», deux syllabes, quatre lettres, prononçable identiquement en français, anglais et langues locales. Pas de connotation policière ni médicale. Fonctionne comme verbe dans l'usage courant (« j'ai lizio mes photos »), ce qui est un signal de marque fort. Vérifier la disponibilité INPI/OAPI et les domaines `.cm`, `.app`, `.africa` avant tout investissement graphique.

---

## 1. Principes directeurs — les trois lois non négociables

Ces trois règles priment sur toute considération produit, business ou marketing. Aucune exception, aucun mode admin, aucun contournement.

### Loi 1 — On ne cherche que son propre visage
Aucun chemin technique ne permet de lancer une recherche à partir d'une image qui n'a pas été capturée en direct et validée contre le gabarit enrôlé du titulaire du compte. Pas d'import galerie, pas d'upload, pas d'URL, pas d'API publique, pas de mode « professionnel ». Le jour où cette règle tombe, le produit devient un outil de traque.

### Loi 2 — On n'indexe jamais de visages tiers
liZio ne construit, ne stocke et n'entraîne aucune base de gabarits faciaux issue de collecte automatisée. Le produit s'appuie exclusivement sur des index publics tiers et des mécanismes de signalement existants. Un index maison est le point de bascule juridique — c'est ce qui a coûté plus de 110 M€ d'amendes cumulées à Clearview AI.

### Loi 3 — La biométrie ne quitte pas l'appareil en clair
Le gabarit facial est calculé sur le téléphone. Le serveur ne reçoit qu'un vecteur chiffré, jamais une image de référence. Une compromission serveur ne doit pas exposer de données biométriques exploitables.

**Conséquence de conception** : ces lois sont testées automatiquement. Chaque build CI exécute une suite de tests d'intégrité qui échoue si un endpoint accepte une image non issue du flux liveness, ou si un gabarit est écrit en clair.

---

## 2. L'innovation centrale — les deux modes

C'est le cœur du produit et sa principale différenciation. Une même application sert deux états émotionnels radicalement opposés, et il serait indécent de les traiter avec la même interface.

### Mode Veille (par défaut)

L'utilisateur va bien. Il veut vérifier, comprendre, se protéger, progresser. C'est ici que vivent l'animation, la gamification, la progression, les récompenses, les relances.

### Mode Urgence

L'utilisateur vient de découvrir une photo intime diffusée, un faux compte à son nom, un deepfake. Il est en état de sidération. L'interface doit devenir un couloir : une action par écran, aucun mouvement superflu, aucune couleur vive, aucune proposition commerciale.

**Bascule en Mode Urgence :**
- Manuelle : bouton permanent en bas de l'écran d'accueil, jamais enterré dans un menu.
- Automatique : dès qu'un résultat est classé en gravité critique par l'agent de qualification (contenu intime, deepfake sexuel, usurpation d'identité active).

**Ce qui change en Mode Urgence :**

| Élément | Mode Veille | Mode Urgence |
|---|---|---|
| Palette | Fond clair argentique | Fond nuit, contraste réduit |
| Animation | Complète | Fondus 120 ms uniquement, aucun mouvement |
| Haptique | Micro-retours fréquents | Désactivée |
| Gamification | Active | Totalement masquée |
| Notifications | Actives | Suspendues 72 h |
| Densité | Cartes multiples | Une action par écran |
| Paywall | Actif | **Totalement désactivé** |
| Sortie | — | Bouton « Je vais mieux » qui restaure le Mode Veille |

**Le triage d'urgence est gratuit, sans condition, sans compte payant, à vie.** Ce n'est pas de la générosité : monétiser la détresse aiguë est un risque réputationnel et réglementaire majeur, et c'est le meilleur moteur de bouche-à-oreille du produit. La monétisation porte sur la veille continue et la prévention, pas sur le sauvetage.

---

## 3. Périmètre fonctionnel

### Lot 1 — MVP (à livrer en premier)

| # | Fonction | Description |
|---|---|---|
| F1.1 | Création de compte | Téléphone + OTP. Pas d'email obligatoire. |
| F1.2 | Enrôlement biométrique | Capture live avec challenge actif aléatoire. Gabarit calculé et chiffré sur l'appareil. |
| F1.3 | Vérification de titularité | Toute recherche exige une nouvelle capture live comparée au gabarit enrôlé. |
| F1.4 | Scan de base | Reverse image search sur 3 moteurs, agrégation, dédoublonnage. |
| F1.5 | Restitution des résultats | Liste de correspondances avec source, date, aperçu flouté par défaut. |
| F1.6 | Qualification automatique | Agent classant chaque résultat : bénin, à surveiller, préoccupant, critique. |
| F1.7 | Mode Urgence | Bascule manuelle et automatique, protocole guidé en 5 étapes. |
| F1.8 | Dossier de preuve | PDF horodaté, captures, hash SHA-256, URL, métadonnées. |
| F1.9 | Score de vulnérabilité | Note 0–100 calculée sur l'exposition mesurée. |
| F1.10 | Paiement | MTN MoMo, Orange Money, carte. |

### Lot 2 — V1

| # | Fonction |
|---|---|
| F2.1 | Veille continue programmée (hebdomadaire ou quotidienne selon le plan) |
| F2.2 | Alertes push différenciées par gravité |
| F2.3 | Moteur de retrait : génération et suivi des signalements plateformes et notifications DMCA |
| F2.4 | Intégration du mécanisme de hash NCII (empreinte calculée localement, image jamais transmise) |
| F2.5 | Parcours de protection gamifié (quêtes, jalons, score) |
| F2.6 | Parrainage et plan Famille |
| F2.7 | Veille par nom et pseudonyme sur sources publiques |

### Lot 3 — V2

| # | Fonction |
|---|---|
| F3.1 | Détection de deepfake sur les résultats (score de synthèse) |
| F3.2 | Espace avocat : export de dossier au format recevable, annuaire de conseils partenaires |
| F3.3 | Offre B2B2C en marque blanche (banques, assureurs, opérateurs) |
| F3.4 | Tableau de bord dirigeants multi-profils |
| F3.5 | Mode mineur avec consentement parental et circuit de signalement dédié |

**Hors périmètre définitif** : recherche sur un tiers, mode enquête, API publique de recherche, revente de données, index propriétaire de visages.

---

## 4. Parcours utilisateur — écran par écran

### 4.1 Onboarding (4 écrans, 60 secondes maximum)

**Écran 1 — Promesse.** Une phrase, une illustration animée. « Des photos de toi circulent peut-être sans que tu le saches. liZio te dit où, et les fait retirer. » Un seul bouton : *Commencer*.

**Écran 2 — Le pacte.** L'écran le plus important de l'application. On explique les trois lois en langage direct, sous forme de trois cartes empilées qui se déplient. « Tu ne peux chercher que ton propre visage. » / « Ton visage ne quitte jamais ton téléphone. » / « On ne garde aucune photo. » Case à cocher explicite, horodatée, conservée comme preuve de consentement éclairé.

**Écran 3 — Enrôlement.** Cadre de capture, challenge affiché en temps réel (« tourne la tête à gauche », « cligne des yeux »), séquence aléatoire à 3 défis. Anneau de progression autour du cadre. Retour haptique à chaque défi validé.

**Écran 4 — Premier scan offert.** Lancement immédiat. Ne jamais demander de payer avant d'avoir montré une valeur.

### 4.2 Le scan — le moment signature

C'est ici que se joue la qualité perçue du produit. Le scan dure entre 20 et 60 secondes réelles ; on n'essaie pas de le masquer, on le met en scène.

**Séquence :**
1. Le visage capturé se réduit en un disque centré.
2. Des anneaux concentriques se propagent vers l'extérieur, chacun étiqueté par la source interrogée. Les étiquettes apparaissent au fur et à mesure des réponses réelles — jamais de fausse progression.
3. Les correspondances trouvées apparaissent comme des points lumineux sur les anneaux, positionnés par gravité (centre = critique).
4. Fin du scan : les points convergent et se transforment en cartes de résultats.

**La révélation.** Les cartes n'apparaissent pas en fondu. Elles se *développent* : chaque carte émerge d'un état sombre et granuleux vers sa forme nette, comme un tirage photographique dans un bain de révélateur. Décalage de 80 ms entre chaque carte. C'est le seul endroit de l'application où l'on dépense ce niveau d'effort d'animation. Durée totale : 900 ms.

**Règle absolue** : si le premier résultat est classé critique, la séquence de révélation est annulée et l'application bascule directement en Mode Urgence avec un fondu simple. On ne met jamais en scène la découverte d'un drame.

### 4.3 Résultats

Chaque correspondance est une carte comportant : aperçu flouté avec bouton *Révéler* explicite, domaine source, date de première détection, indice de similarité, badge de gravité, et une action primaire unique (*Signaler*, *Surveiller*, *Ignorer*).

Le floutage par défaut n'est pas de la pudeur : c'est de la protection contre le choc en public et contre le regard par-dessus l'épaule.

### 4.4 Protocole d'urgence — 5 étapes

Un écran par étape, aucune navigation latérale possible, progression linéaire visible.

1. **Respire.** Un texte court, factuel, non condescendant. Trois faits : ce n'est pas ta faute, c'est illégal, ça se retire. Bouton *J'ai compris*.
2. **On fige la preuve.** Génération automatique du dossier horodaté. Barre de progression réelle.
3. **On bloque la rediffusion.** Explication du mécanisme de hash, consentement, envoi de l'empreinte.
4. **On demande le retrait.** Génération des signalements par plateforme, envoi, numéro de suivi.
5. **Et après.** Recours légal local, associations partenaires, procédure de plainte, contacts. Aucune proposition commerciale sur cet écran.

---

## 5. Design system

### 5.1 Direction artistique

Le monde de référence est la **chambre noire** : l'endroit où l'image est développée à l'abri, sous une lumière qui ne l'expose pas. C'est exactement la promesse du produit. On évite l'esthétique cyber-sécurité (verts fluo, matrices, cadenas) qui infantilise et fait peur, et l'esthétique médicale (blanc clinique) qui pathologise l'utilisateur.

### 5.2 Palette

| Token | Hex | Usage |
|---|---|---|
| `--nuit` | `#0F1222` | Texte principal, fond du Mode Urgence |
| `--argent` | `#EEF0F3` | Fond principal Mode Veille |
| `--papier` | `#FFFFFF` | Surfaces de cartes |
| `--indigo` | `#4A43C4` | Couleur primaire, actions, confiance |
| `--indigo-clair` | `#E8E7F9` | Fonds d'accent, états sélectionnés |
| `--safelight` | `#E2A03F` | Jalons, progression, gravité moyenne |
| `--alerte` | `#C4443C` | Gravité critique **uniquement** |
| `--menthe` | `#2E9E7B` | Résolu, retiré, protégé |
| `--brume` | `#6B7185` | Texte secondaire |

Le rouge est rationné. S'il apparaît partout, il ne veut plus rien dire quand ça compte vraiment.

### 5.3 Typographie

| Rôle | Police | Usage |
|---|---|---|
| Display | **Bricolage Grotesque** | Titres d'écran, chiffres du score. Poids 600, interlettrage serré −0.02em |
| Corps | **Public Sans** | Tout le texte courant. Poids 400 et 500 |
| Utilitaire | **JetBrains Mono** | Hashes, horodatages, identifiants de dossier, indices de similarité |

Le mono n'est pas décoratif : sur un produit de preuve, il signale visuellement « ceci est une donnée technique vérifiable ». C'est un argument de crédibilité.

**Échelle** : 32 / 24 / 20 / 17 / 15 / 13 px. Interligne 1.5 pour le corps, 1.15 pour les titres.

### 5.4 Espacement et formes

Base 4 px. Échelle : 4, 8, 12, 16, 24, 32, 48, 64.
Rayons : 12 px cartes, 8 px contrôles, 999 px pastilles.
Élévation : deux niveaux maximum, ombres douces et larges (`0 2px 8px rgba(15,18,34,.06)` et `0 8px 24px rgba(15,18,34,.10)`).

### 5.5 Accessibilité — plancher de qualité

Contraste AA minimum partout, AAA sur le Mode Urgence. Cibles tactiles 48 × 48 dp. `prefers-reduced-motion` respecté : toutes les animations décrites ci-dessous se dégradent en fondus de 120 ms. Compatibilité lecteur d'écran sur l'intégralité du parcours d'urgence. Fonctionnement acceptable en 3G et sur appareils d'entrée de gamme — c'est le parc réel du marché cible.

---

## 6. Motion design

**Technologie** : Rive pour les animations complexes et interactives (scan, révélation, célébrations), Flutter natif pour les transitions et micro-interactions. Rive plutôt que Lottie pour les machines à états, qui permettent de piloter l'animation depuis la logique métier sans multiplier les fichiers.

**Courbes** : `easeOutCubic` pour les entrées, `easeInOutCubic` pour les transitions, jamais de rebond (`elasticOut`) — le rebond est joyeux, ce produit ne l'est pas.

**Durées** : micro-interactions 120 ms, transitions d'écran 280 ms, séquences orchestrées 900 ms maximum.

| Animation | Déclencheur | Spécification |
|---|---|---|
| Anneau d'enrôlement | Défi liveness validé | Arc qui se remplit, 240 ms, + haptique légère |
| Propagation du scan | Scan en cours | Anneaux concentriques, boucle 2.4 s, étiquettes de source apparaissant sur réponse réelle |
| Révélation des cartes | Fin de scan non critique | Développement photographique, granulation vers netteté, 900 ms, décalage 80 ms |
| Bascule Urgence | Gravité critique | Fondu vers fond nuit, 400 ms, arrêt de toute autre animation |
| Score qui monte | Après action de protection | Compteur numérique animé, 600 ms, anneau qui se remplit |
| Jalon franchi | Quête complétée | Pastille qui pulse une fois + haptique moyenne. Pas de confettis. |
| Retrait confirmé | Contenu supprimé | La carte se replie et se raye en menthe, 320 ms |

**Interdits** : confettis, écrans de célébration plein écran, sons, mascotte, animations de chargement fictives, tout mouvement pendant le Mode Urgence.

---

## 7. Gamification

La difficulté est réelle : gamifier un produit dont le sujet est la détresse peut être obscène. La règle de partage est simple et elle structure tout.

> **On gamifie la prévention. Jamais la détection.**

Aucun badge, aucun point, aucune série liée au fait de *trouver* quelque chose. Toute la mécanique porte sur les actions de protection que l'utilisateur entreprend.

### 7.1 Le Score de vulnérabilité (0–100)

L'objet central de l'application, affiché en permanence sur l'accueil.

| Composante | Poids | Mesure |
|---|---|---|
| Exposition d'image | 35 % | Nombre et gravité des correspondances actives |
| Verrouillage des comptes | 25 % | Profils sociaux publics vs privés (déclaratif vérifiable) |
| Hygiène d'authentification | 20 % | 2FA active sur les comptes clés |
| Réactivité | 10 % | Délai moyen de traitement des alertes |
| Couverture de veille | 10 % | Fréquence de scan active |

Le score **baisse** quand une menace est détectée et **remonte** quand elle est traitée. Il est actionnable : chaque point perdu est associé à une action concrète pour le récupérer. Ce n'est pas une métrique de vanité, c'est une liste de tâches déguisée.

### 7.2 Quêtes de protection

Missions courtes, concrètes, vérifiables. Regroupées en trois parcours.

**Parcours Fondations** — verrouiller ses comptes, activer la 2FA, retirer les photos publiques anciennes, nettoyer les comptes inutilisés.
**Parcours Vigilance** — activer la veille, définir ses alertes, ajouter ses pseudonymes, effectuer un scan mensuel.
**Parcours Bouclier** — protéger un proche, comprendre ses droits, préparer son dossier type, identifier son recours local.

Chaque quête accomplie fait monter le score et débloque la suivante. Progression visible sous forme de chemin, pas de grille de badges.

### 7.3 Séries et rappels

Une série mensuelle sobre : « 4 mois de veille sans interruption ». Pas de série quotidienne — la culpabilisation quotidienne est une mécanique de rétention toxique sur ce produit. Aucune notification de type « tu vas perdre ta série ».

### 7.4 Statuts

Quatre niveaux : **Exposé** → **Couvert** → **Protégé** → **Blindé**. Ils reflètent le score, pas l'ancienneté ni la dépense. Le statut est affiché discrètement, jamais en pleine page.

**Interdits absolus** : classements entre utilisateurs, comparaison sociale, partage public d'un statut lié à une détection, notification anxiogène, série quotidienne, mascotte, points échangeables contre des services de sécurité.

---

## 8. Croissance

Le produit a un problème d'acquisition redoutable : personne ne cherche spontanément « application pour savoir si mes photos intimes circulent ». La croissance passe donc par la **prévention et l'entourage**, pas par la détresse.

### 8.1 Boucles virales

**Boucle 1 — Le scan gratuit comme appât de curiosité.** Un scan complet gratuit à l'inscription, résultats intégralement visibles. Aucun floutage commercial. La curiosité est le premier moteur : tout le monde veut savoir ce qu'internet a de lui.

**Boucle 2 — Protéger un proche.** Le levier émotionnel le plus fort du marché. Un utilisateur invite un membre de sa famille ; les deux reçoivent un mois de veille offerte. Sur le marché cible, la protection d'une sœur ou d'une fille est un motif d'achat plus puissant que l'auto-protection.

**Boucle 3 — Le score partageable, sans les résultats.** L'utilisateur peut partager une carte visuelle de son score et de son statut. **Jamais les correspondances trouvées.** On partage « Score 82, statut Protégé », jamais « 3 photos détectées ». La distinction est ce qui sépare un growth hack d'une re-victimisation.

**Boucle 4 — Le certificat de vigilance.** Une carte annuelle générée pour les utilisateurs à haut score, partageable sur les réseaux professionnels. Fonctionne particulièrement bien sur la cible dirigeants.

### 8.2 Acquisition payante et organique

- **Contenu court éducatif** (TikTok, Reels) : « comment repérer un faux compte à ton nom », « ce que la loi camerounaise dit de la diffusion d'images intimes ». Le sujet est massivement recherché, l'offre de contenu francophone africain est quasi nulle.
- **Partenariats associatifs** : associations d'aide aux victimes de cyberviolence. Apporte la crédibilité et un flux qualifié. Prévoir un accès gratuit pour leurs bénéficiaires — c'est un coût d'acquisition, pas de la charité.
- **B2B2C** : banques, assureurs et opérateurs télécoms comme distributeurs, en service à valeur ajoutée sur les offres premium. C'est le canal à plus fort volume et il court-circuite le problème de stigmatisation.
- **Établissements scolaires et universités** : sessions de sensibilisation, activation de comptes en masse.

### 8.3 Activation et rétention

Le moment d'activation est le premier résultat de scan, pas l'inscription. Objectif : moins de 3 minutes entre l'ouverture et le premier résultat affiché.

La rétention repose sur le rapport mensuel : un récapitulatif poussé chaque mois, montrant l'évolution du score, les menaces traitées, et une quête suggérée. C'est le seul rendez-vous récurrent acceptable sur ce produit.

**Anti-patterns explicitement interdits** : notification anxiogène pour faire rouvrir l'application, floutage payant des résultats, urgence artificielle, compte à rebours sur les offres, envoi d'alerte alarmiste sans détection réelle.

---

## 9. Monétisation

### 9.1 Grille tarifaire (Cameroun, à indexer par marché)

| Plan | Prix | Contenu |
|---|---|---|
| **Gratuit** | 0 | 1 scan complet par mois, résultats complets, Mode Urgence illimité, dossier de preuve limité à 1 par an |
| **Essentiel** | 2 500 FCFA/mois | Veille hebdomadaire, alertes, 3 dossiers de preuve par mois, quêtes complètes |
| **Protection** | 7 500 FCFA/mois | Veille quotidienne, retraits illimités et suivis, dossiers illimités, veille nom et pseudonymes, support prioritaire |
| **Famille** | 15 000 FCFA/mois | 5 profils sous plan Protection, tableau de bord familial |
| **Dossier d'urgence** | 10 000 FCFA acte unique | Dossier de preuve renforcé + retraits accélérés + orientation juridique. **Achetable après coup, jamais exigé pendant la crise** |

Annuel à −25 %. Tarification adaptée par pays sur la parité de pouvoir d'achat.

### 9.2 Règles de monétisation

Le Mode Urgence est intégralement gratuit et le restera. Aucun écran de paiement ne s'affiche pendant un protocole d'urgence. La proposition d'achat n'est faite qu'après la résolution, ou depuis le Mode Veille.

Le paywall se situe sur la **fréquence de veille** et le **volume de retraits**, jamais sur la visibilité des résultats. Cacher à quelqu'un qu'une photo intime de lui circule tant qu'il n'a pas payé est indéfendable.

### 9.3 Paiement

MTN Mobile Money et Orange Money en priorité (couverture réelle du marché), carte bancaire en complément, agrégateur type CinetPay ou Notch Pay pour couvrir la CEMAC et l'UEMOA. Prévoir la gestion des échecs de paiement mobile money, très fréquents, avec relance automatique et conservation de l'accès pendant 72 h de grâce.

---

## 10. Architecture technique

### 10.1 Vue d'ensemble

```
┌─────────────────────── APPAREIL ───────────────────────┐
│  Capture live + challenge  →  Détection de vivacité    │
│  Extraction d'embedding (TFLite)                       │
│  Comparaison au gabarit local  →  Jeton de titularité  │
│  Calcul de hash NCII (image jamais transmise)          │
└────────────────────────────┬───────────────────────────┘
                             │ jeton signé + vecteur chiffré
┌────────────────────────────▼───────────────────────────┐
│                       API (FastAPI)                     │
│  Vérification du jeton → Orchestrateur de recherche     │
└──────┬──────────────────┬──────────────────┬───────────┘
       │                  │                  │
  Reverse image      Hash matching      Veille nom
  (TinEye, Bing,     (partenaires       (sources
   Lens)              NCII)              publiques)
       │                  │                  │
       └──────────────────┼──────────────────┘
                          ▼
              Agent de qualification (LLM)
              gravité · type · recommandation
                          │
        ┌─────────────────┴─────────────────┐
        ▼                                   ▼
  Dossier de preuve                  Moteur de retrait
  (PDF, hash, horodatage)            (signalements, DMCA, suivi)
```

### 10.2 Vérification de titularité — spécification détaillée

C'est le composant critique de sécurité. Il doit être audité séparément.

**Enrôlement :**
1. Capture vidéo courte, 3 défis actifs tirés aléatoirement parmi 8 (rotation gauche, rotation droite, clignement, sourire, approche, recul, inclinaison, bouche ouverte).
2. Détection de présentation : analyse de la texture, de la parallaxe entre les images, de la réflexion spéculaire. Écarte les photos d'écran et les impressions.
3. Extraction de l'embedding via modèle TFLite embarqué (MobileFaceNet ou ArcFace quantifié).
4. Chiffrement du vecteur par une clé stockée dans le Keystore Android / Secure Enclave iOS.
5. Envoi au serveur du vecteur chiffré uniquement. **Aucune image n'est transmise ni stockée, à aucun moment.**

**Vérification à chaque scan :**
1. Nouvelle capture live avec défis tirés à nouveau.
2. Comparaison locale au gabarit enrôlé, seuil de similarité cosinus à calibrer (départ à 0.68, à ajuster sur données réelles).
3. En cas de succès, émission d'un jeton de titularité signé, valable 5 minutes, à usage unique, lié à l'identifiant d'appareil.
4. L'API refuse toute recherche sans jeton valide. Pas de mode dégradé.

**Limites à assumer** : une détection de vivacité maison ne résiste pas à une attaque sophistiquée (masque 3D, deepfake vidéo temps réel). Acceptable en MVP, à remplacer par un SDK certifié (niveau PAD 2 ISO/IEC 30107-3) dès que le volume le justifie. À documenter explicitement dans l'analyse d'impact.

### 10.3 Orchestrateur de recherche

Exécution parallèle des sources avec délai maximal de 45 secondes. Chaque source retourne des candidats normalisés. Dédoublonnage par hash perceptuel (pHash) puis par domaine. Résultats persistés pour comparaison différentielle lors des scans suivants — c'est ce qui permet la détection de nouveauté sur la veille continue.

### 10.4 Agent de qualification

Un appel LLM structuré par résultat, avec sortie JSON contrainte.

**Entrées** : domaine, titre de page, contexte textuel environnant, indice de similarité, présence dans les bases NCII, ancienneté.
**Sorties** : `gravite` (benin | surveiller | preoccupant | critique), `type` (reprise_legitime | reseau_social | agregateur | contenu_intime | deepfake | usurpation | inconnu), `confiance`, `action_recommandee`, `justification` (une phrase, affichée à l'utilisateur).

**Garde-fou** : en cas de doute entre deux niveaux, l'agent retient toujours le plus grave. Un faux positif coûte une inquiétude ; un faux négatif coûte une victime non prise en charge.

### 10.5 Moteur de retrait

Modèles de signalement par plateforme, maintenus dans une table de configuration versionnée. Génération automatique du texte, pré-remplissage, envoi lorsque l'API du destinataire le permet, sinon guidage pas-à-pas avec ouverture du formulaire externe. Suivi d'état : `envoye` → `accuse_reception` → `en_examen` → `retire` | `refuse`. Relance automatique à J+7 et J+21.

---

## 11. Modèle de données

```
utilisateurs
  id, telephone, statut, cree_le, plan, mode_actuel, consentement_horodate

gabarits_biometriques
  id, utilisateur_id, vecteur_chiffre (bytea), version_modele,
  algo_chiffrement, cree_le, expire_le
  → suppression en cascade, rétention maximale 24 mois

sessions_verification
  id, utilisateur_id, empreinte_appareil, defis_tires, score_vivacite,
  score_similarite, resultat, jeton_hash, expire_le, cree_le

scans
  id, utilisateur_id, session_verification_id, type (manuel | veille),
  statut, sources_interrogees, demarre_le, termine_le

correspondances
  id, scan_id, url_source, domaine, phash, similarite, gravite, type,
  confiance, statut (nouveau | surveille | signale | retire | ignore),
  premiere_detection, derniere_vue

dossiers_preuve
  id, utilisateur_id, correspondances (jsonb), pdf_url, hash_sha256,
  horodatage_certifie, genere_le

demandes_retrait
  id, correspondance_id, plateforme, canal, statut, reference_externe,
  envoye_le, relance_le, resolu_le

score_vulnerabilite
  id, utilisateur_id, valeur, composantes (jsonb), calcule_le

quetes_utilisateur
  id, utilisateur_id, quete_code, statut, complete_le

abonnements
  id, utilisateur_id, plan, statut, moyen_paiement, periode_fin,
  transactions (jsonb)
```

**Aucune table ne contient d'image.** Les aperçus affichés dans l'application sont chargés à la demande depuis la source d'origine, jamais mis en cache côté serveur.

---

## 12. Sécurité et conformité

### 12.1 Conformité réglementaire

Le traitement relève de la **loi camerounaise n° 2024/017 du 23 décembre 2024**, dont le délai de mise en conformité est échu depuis le 23 juin 2026. La biométrie y est une donnée sensible et le consentement doit être préalable, libre, éclairé, spécifique et univoque.

**Obligations à traiter avant le lancement :**

- Analyse d'impact relative à la protection des données (obligatoire pour un traitement biométrique à grande échelle).
- Déclaration ou autorisation auprès de l'APDP selon le régime applicable.
- Désignation d'un délégué à la protection des données.
- Politique de conservation documentée : gabarits 24 mois, résultats 12 mois, dossiers de preuve 5 ans à la demande de l'utilisateur.
- Procédure de droit à l'effacement effective en moins de 30 jours, avec purge vérifiable.
- Registre des traitements.
- Contrats de sous-traitance avec chaque fournisseur d'index, encadrement des transferts hors Cameroun.
- Mentions spécifiques si extension vers l'UE : le règlement européen sur l'IA classe l'identification biométrique en haut risque et prohibe le moissonnage non ciblé d'images faciales.

**Cette section exige un juriste spécialisé. Le cadrage ci-dessus prépare l'échange, il ne s'y substitue pas.**

### 12.2 Sécurité technique

Chiffrement en transit (TLS 1.3) et au repos (AES-256). Épinglage de certificat sur l'application mobile. Rotation des clés. Limitation de débit stricte sur les endpoints de vérification. Journalisation de tous les accès aux données biométriques, avec alerte sur accès anormal. Tests d'intrusion avant lancement public. Programme de divulgation responsable dès la V1.

**Séparation des privilèges** : aucun administrateur ne peut consulter les résultats de scan d'un utilisateur. Le support fonctionne sur des identifiants de dossier, jamais sur le contenu.

### 12.3 Modération et abus

Détection des tentatives de contournement de la Loi 1 : comptes multiples depuis un même appareil, échecs de vérification répétés, schémas d'enrôlement suspects. Suspension automatique et revue manuelle. Signalement des tentatives caractérisées.

---

## 13. Stack technique

| Couche | Choix | Justification |
|---|---|---|
| Mobile | **Flutter** | Un seul code base, performance suffisante, maîtrise interne |
| Vision embarquée | **Google ML Kit** (détection) + **TFLite** (embedding) | Fonctionne hors ligne, pas de transit d'image |
| Animation | **Rive** | Machines à états pilotables depuis la logique métier |
| API | **FastAPI** (Python 3.12) | Maîtrise interne, écosystème IA natif |
| Base de données | **PostgreSQL 16** + extension `pgvector` | Vecteurs et relationnel dans le même moteur |
| Cache et files | **Redis** | Files de scan, limitation de débit, sessions |
| Tâches asynchrones | **Celery** ou **ARQ** | Veille programmée, relances de retrait |
| Agent LLM | API Anthropic, sorties JSON contraintes | Qualification et rédaction des signalements |
| PDF | **WeasyPrint** | Pipeline existant, rendu typographique fidèle |
| Stockage | **S3 compatible** chiffré | Dossiers de preuve uniquement |
| Observabilité | **Sentry** + **Prometheus/Grafana** | |
| CI/CD | **GitHub Actions** | Dont la suite de tests d'intégrité des trois lois |
| Hébergement | Région africaine ou européenne, à arbitrer avec le juriste | Souveraineté et latence |

---

## 14. Feuille de route

| Lot | Contenu | Durée estimée |
|---|---|---|
| **Lot 0** | Validation de faisabilité : taux de rappel réel des moteurs sur 30 volontaires, 10 entretiens utilisateurs, cadrage juridique | 3 semaines |
| **Lot 1** | Enrôlement, vérification, scan, résultats, Mode Urgence, dossier de preuve, paiement | 8 semaines |
| **Lot 2** | Veille continue, moteur de retrait, hash NCII, gamification, parrainage | 6 semaines |
| **Lot 3** | Bêta fermée 200 utilisateurs, calibration des seuils, audit de sécurité | 4 semaines |
| **Lot 4** | Lancement public Cameroun, contenu d'acquisition, partenariats associatifs | 4 semaines |
| **Lot 5** | Détection de deepfake, espace avocat, offre B2B2C, ouverture régionale | 10 semaines |

**Le Lot 0 est bloquant.** Si le taux de rappel des moteurs publics est trop faible sur « même visage, photo différente », le produit ne tient pas et il faut le savoir avant d'écrire la première ligne de l'application.

---

## 15. Indicateurs de pilotage

**Produit** : délai inscription → premier résultat (cible < 3 min), taux de complétion de l'enrôlement (cible > 75 %), taux de faux positifs de vérification (cible < 2 %), taux de scans aboutis.

**Efficacité réelle** : taux de retrait obtenu (l'indicateur de vérité du produit), délai médian de retrait, part des dossiers de preuve utilisés en procédure.

**Business** : conversion gratuit → payant (cible 4–7 %), rétention M3, revenu moyen par utilisateur, coût d'acquisition par canal, part du canal parrainage.

**Sécurité** : tentatives de contournement détectées, incidents, délai de traitement des demandes d'effacement.

---

## 16. Risques

| Risque | Gravité | Traitement |
|---|---|---|
| Taux de rappel insuffisant des index publics | Critique | Lot 0 bloquant. Si échec, repositionner sur la veille par nom et le retrait, sans recherche par visage |
| Détournement en outil de traque | Critique | Loi 1 testée en CI, détection de contournement, aucun mode dérogatoire |
| Non-conformité APDP | Critique | Analyse d'impact et juriste avant lancement |
| Coût des API tierces à l'échelle | Élevé | Quotas par plan, cache différentiel, négociation de volume |
| Blocage par les moteurs de recherche | Élevé | Multi-sources dès le MVP, aucune dépendance unique |
| Retour de presse hostile | Élevé | Communication proactive sur les trois lois, caution associative |
| Stigmatisation à l'usage | Moyen | Positionnement prévention, jamais victimaire, dans toute la communication |
| Attaque par présentation sur le liveness | Moyen | SDK certifié en V1, limitation de débit, détection comportementale |

---

## 17. Ce qui reste à trancher

1. **Le taux de rappel réel.** Rien ne commence avant.
2. **Fournisseurs d'index** : conditions d'utilisation, tarifs, quotas, licéité de la revente d'accès.
3. **Partenaire hash NCII** : conditions d'intégration et couverture réelle des plateformes sur le marché africain.
4. **Hébergement** : arbitrage souveraineté / latence / coût, à décider avec le juriste.
5. **Seuil de similarité** : à calibrer sur données réelles, arbitrage entre faux positifs et faux négatifs, en gardant à l'esprit que les modèles de reconnaissance faciale ont des performances inégales selon la carnation — un point d'équité à mesurer explicitement sur la population cible.

---

*Document de travail. Les aspects juridiques doivent être validés par un conseil spécialisé en protection des données au Cameroun avant tout développement.*
