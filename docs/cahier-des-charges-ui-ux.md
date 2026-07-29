# liZio — Cahier des charges UI/UX

**La chambre noire — v1.0 · Juillet 2026**
Document de référence design. Destiné aux designers produit, motion designers et à l'implémentation Flutter / Rive.

> Ce document supersède les §5 et §6 du [cahier des charges](cahier-des-charges.md) (palette et motion).

---

## 0. Intention

En 2026 l'esthétique n'est pas un habillage, c'est le premier argument de conversion. Mais pour un produit dont le sujet est l'atteinte à l'image, le beau ne peut pas être gratuit : il doit rassurer, pas exciter. La ligne directrice de tout ce document :

> **liZio est somptueux et calme.** Jamais spectaculaire pour le plaisir de l'être. La beauté sert la confiance.

Un utilisateur ouvre liZio dans deux états opposés : la curiosité tranquille, ou la panique. Le design doit être assez raffiné pour séduire le premier, et assez sobre pour ne pas agresser le second. Un seul système visuel, deux tempéraments.

---

## 1. Le concept fondateur — la chambre noire

Tout découle d'une métaphore, et elle n'est pas décorative : elle structure la couleur, le mouvement, le vocabulaire et l'émotion.

**La chambre noire, c'est l'endroit où l'on développe une image en secret, sous une lumière qui ne l'abîme pas, à l'abri de toute exposition.** C'est littéralement la promesse du produit : reprendre le contrôle de sa propre image, en lieu sûr.

De cette métaphore naît une **sémantique chimique** qui donne un sens à chaque couleur et à chaque état — c'est la signature intellectuelle du design, celle qu'aucun concurrent n'a :

| Élément du labo | Rôle produit |
|---|---|
| **Le safelight** (lumière inactinique ambrée) | La promesse : ici, la lumière ne t'expose pas. Ambiance permanente. |
| **Le révélateur** | Le processus de découverte — le scan, la recherche |
| **Le fixateur** | Ce qui rend l'image sûre et permanente — l'état « protégé », « retiré » |
| **La surexposition** | L'image ruinée par une lumière non voulue — la fuite, la menace critique |
| **Le tirage** | La preuve, le résultat matérialisé — les cartes de résultat, le dossier |

Ce système fait que la couleur d'alerte ne s'appelle pas « rouge » mais « surexposition », et que le vert de résolution s'appelle « fixateur ». Les designers, les devs et le marketing parlent tous la même langue, et cette langue raconte le produit.

---

## 2. La signature — deux moments qu'on n'oublie pas

Un bon produit a **une** chose mémorable. liZio en a deux, complémentaires : une ambiante, une événementielle.

### 2.1 Le Safelight (signature ambiante)

Une lueur ambrée très douce vit en permanence sur un bord de l'écran, en mode sombre. C'est le safelight du labo — la seule lumière chaude dans une pièce sombre. Elle **respire** lentement (cycle de 6 s, opacité oscillant entre 0.04 et 0.08). Elle dit, sans un mot : *tu es dans un endroit protégé.*

En mode Urgence, le safelight s'éteint presque et vire au neutre froid. La pièce se fait silencieuse. Ce simple changement de lumière signale le basculement émotionnel avant même que l'utilisateur lise quoi que ce soit.

### 2.2 La Révélation (signature événementielle)

Tout ce qui compte dans liZio **émerge comme un tirage dans le bain de révélateur** : du grain et de l'obscurité vers la netteté. Ce n'est pas un fondu. C'est un développement.

Choreographie type (720 ms) :
1. La zone est d'abord un champ de grain animé sombre (bruit subtil, ~8 % d'opacité).
2. Le contenu remonte : le grain se dissipe du centre vers les bords, la netteté se fixe.
3. Une onde de safelight (bloom ambré) traverse la surface une fois, de gauche à droite.
4. La forme finale se stabilise, le grain résiduel se fige à 2 %.

Utilisée à chaque moment de vérité : premier résultat, montée du score, génération du dossier, confirmation de protection. **Un seul niveau d'effort d'animation, réservé à ces instants.** Partout ailleurs, sobriété.

**Règle inviolable :** si le résultat révélé est critique, la Révélation est annulée. On ne met jamais en scène la découverte d'un drame. Fondu simple, bascule Urgence.

---

## 3. Direction artistique

### 3.1 Ambiance

Sombre, profonde, intime, argentique. On pense au bleu-noir d'un labo à peine éclairé, au grain de l'argentique, au tirage baryté qui flotte dans le bac, à la lumière projetée de l'agrandisseur. Premium sans être froid. Sérieux sans être clinique.

### 3.2 Le parti pris fort : sombre d'abord, les tirages sont clairs

L'app **vit dans le noir**. L'environnement est bleu-nuit. Mais les résultats photographiques et les preuves apparaissent sur des surfaces **claires** — les « tirages » — comme de vrais tirages barytés qui flottent dans la pièce sombre. Ce contraste est la beauté centrale : des prints lumineux posés sur le bleu-noir, effleurés par le safelight.

Ce choix évite aussi le piège du design IA générique « fond noir + un seul accent fluo » : ici il y a deux lumières (indigo froid de l'agrandisseur, ambre chaud du safelight) et de grandes surfaces claires signifiantes. Ce n'est pas un thème sombre monochrome, c'est une pièce éclairée à dessein.

### 3.3 Références mentales

Le tirage argentique qui apparaît. La lumière rouge du labo. Le négatif sur table lumineuse. La table de montage. Le contact sheet (planche-contact) — une grille de vignettes, qui inspire directement l'écran de résultats.

### 3.4 Interdits esthétiques

- Aucun cadenas, bouclier, empreinte digitale stylisée, œil, ni aucune icône « sécurité » convenue.
- Aucun vert néon, aucune matrice de code, aucun glitch, aucun hacker à capuche.
- Aucun blanc clinique plein écran (registre médical proscrit).
- Aucune 3D tape-à-l'œil, aucun dégradé arc-en-ciel, aucun glassmorphism gratuit.
- Aucune illustration « corporate memphis » (petits personnages plats colorés).
- Aucun rebond (elasticOut) : le rebond est joyeux, ce produit ne l'est pas.

---

## 4. Système de couleur

Valeurs pensées pour le **mode sombre en premier**. Les surfaces « tirage » claires portent leurs propres valeurs de texte.

### 4.1 Environnement et surfaces

| Token | Hex | Rôle |
|---|---|---|
| `--chambre` | `#0B0E1A` | Le fond, la pièce. Bleu-noir, jamais noir pur |
| `--chambre-profonde` | `#070912` | Vignettage des bords, fond du mode Urgence |
| `--bac` | `#14182A` | Surface élevée sombre : cartes de chrome, feuilles, nav |
| `--bac-haut` | `#1C2138` | Deuxième niveau d'élévation |
| `--tirage` | `#FAF9F6` | Surface claire, réservée aux résultats photo et aux preuves |
| `--tirage-ombre` | `#EDEAE3` | Bord et grain des tirages |

### 4.2 Accents chimiques

| Token | Hex | Sémantique | Usage |
|---|---|---|---|
| `--faisceau` | `#6B63F0` | L'agrandisseur, la lumière d'analyse | Action primaire, liens, sélection, confiance |
| `--faisceau-halo` | `#9A6BF0` | Fin du dégradé du faisceau | Uniquement en dégradé sur le scan et le héros |
| `--safelight` | `#E8A13D` | La lumière protectrice, l'ambiance | Jalons, progression, gravité « à surveiller », lueur ambiante |
| `--safelight-braise` | `#C87A2E` | Safelight assombri | Gravité « préoccupant » |
| `--fixateur` | `#34C79A` | Ce qui rend sûr | Protégé, retiré, résolu, succès |
| `--surexposition` | `#F0564E` | La fuite, l'image ruinée | **Gravité critique uniquement** |
| `--argent` | `#ECEEF2` | Halogénure d'argent | Texte principal sur fond sombre |
| `--brume` | `#8A90A6` | — | Texte secondaire sur fond sombre |
| `--brume-basse` | `#565C72` | — | Texte tertiaire, désactivé |

### 4.3 Sur surface « tirage » (claire)

| Token | Hex | Rôle |
|---|---|---|
| `--tirage-encre` | `#12141F` | Texte principal sur tirage |
| `--tirage-brume` | `#5B6070` | Texte secondaire sur tirage |
| `--tirage-faisceau` | `#5249D6` | Faisceau assombri, lisible sur clair |

### 4.4 Le dégradé signature — « Le Faisceau »

Un seul dégradé dans toute l'app, celui de la lumière de l'agrandisseur.
`linear-gradient(155deg, #6B63F0 0%, #9A6BF0 100%)`
Réservé à : l'anneau du scan, le cadran de score en état actif, le bouton principal en état pressé, le halo du premier lancement. **Jamais en fond de section, jamais en aplat de carte.** Le dégradé est un événement, pas une texture.

### 4.5 Règles de couleur non négociables

- **Le rouge est rationné.** `--surexposition` n'apparaît que pour le critique. S'il est partout, il ne veut plus rien dire quand une vie est en jeu.
- Le safelight ambré porte toute la chaleur et la progression positive. C'est la couleur qu'on voit le plus après l'argent.
- Le fixateur (menthe) ne s'emploie que pour une résolution réelle : contenu retiré, compte sécurisé, menace neutralisée. Jamais décoratif.
- Contraste minimum AA partout. AAA sur tout le parcours d'urgence.

---

## 5. Typographie

### 5.1 Familles

| Rôle | Police | Justification |
|---|---|---|
| **Display** | **Bricolage Grotesque** (variable) | Grotesque chaleureuse et légèrement irrégulière. Humaine, pas corporate. Porte l'identité |
| **Corps** | **Public Sans** | Neutre, très lisible, ouverte, moins vue qu'Inter. Le lit de lecture |
| **Donnée / Preuve** | **JetBrains Mono** | Hashes, horodatages, identifiants, indices de similarité, coordonnées. Signale visuellement « donnée vérifiable » — c'est un argument de crédibilité forensique |

Le choix du mono n'est pas stylistique : sur un produit de preuve, tout ce qui est technique et vérifiable est en mono. C'est ce qui fait qu'un dossier liZio *a l'air* recevable.

### 5.2 Échelle (mobile, px)

| Niveau | Taille | Interligne | Graisse | Interlettrage |
|---|---|---|---|---|
| Display XL | 40 | 1.05 | 620 | −0.03em |
| Display | 32 | 1.10 | 600 | −0.02em |
| Titre | 24 | 1.15 | 600 | −0.01em |
| Rubrique | 20 | 1.25 | 560 | 0 |
| Sous-titre | 17 | 1.35 | 520 | 0 |
| Corps | 15 | 1.55 | 400 | 0 |
| Légende | 13 | 1.45 | 440 | 0.01em |
| Micro | 11 | 1.35 | 500 | 0.04em, capitales |

Le chiffre du score et les grands nombres exploitent l'axe variable de Bricolage jusqu'à 680 et un chiffrage tabulaire.

### 5.3 Traitement

Les titres d'écran sont posés bas à gauche, généreux, jamais centrés timidement. Le micro en capitales espacées sert d'étiquette de section (façon planche-contact annotée). Le corps ne descend jamais sous 15 px — on lit ce produit dans des états de stress.

---

## 6. Grille, espacement, structure

- **Base 4 px.** Échelle d'espacement : 4, 8, 12, 16, 20, 24, 32, 40, 56, 72.
- **Marge d'écran : 20 px.** Respiration prioritaire sur la densité.
- **Grille souple 4 colonnes** en mobile, gouttière 12 px, pour aligner les grilles de résultats (la planche-contact).
- **Zones tactiles : 48 × 48 dp minimum**, toujours.
- **Rythme vertical :** un écran, une idée dominante. Le bloc principal occupe le tiers supérieur, l'action vit dans le pouce (bas).
- **Safe areas** respectées ; l'action primaire flotte au-dessus de la zone home indicator avec un dégradé de masquage `--chambre` → transparent.

---

## 7. Élévation, matières, texture

Deux niveaux d'élévation maximum. L'élévation dans une chambre noire, ce n'est pas une ombre portée dure — c'est de la lumière qui touche une surface.

| Niveau | Surface | Traitement |
|---|---|---|
| 0 | `--chambre` | Le fond, vignettage doux vers `--chambre-profonde` aux bords |
| 1 | `--bac` | Ombre large et douce `0 8px 32px rgba(0,0,0,.40)` + liseré interne haut `1px rgba(255,255,255,.05)` |
| 2 (tirage) | `--tirage` | Ombre profonde `0 16px 48px rgba(0,0,0,.55)` — le tirage flotte franchement au-dessus de la pièce |

**Le grain.** Une texture de bruit très fine (2–3 % d'opacité) recouvre l'ensemble. C'est l'âme argentique du produit. Elle est fixe, subtile, jamais animée sauf pendant la Révélation. Sur les tirages clairs, le grain est un peu plus présent (4 %) : ce sont de vraies photos.

**Le verre, avec parcimonie.** Un flou d'arrière-plan léger (blur 20) uniquement sous les feuilles modales et la barre de navigation, pour que la pièce reste visible derrière. Nulle part ailleurs.

---

## 8. Iconographie

- Style **linéaire, trait 1.75 px, bouts arrondis**, angles adoucis (rayon 2). Cohérent avec la douceur générale.
- Jeu personnalisé pour les concepts propres à liZio : le scan, le tirage, le safelight, le fixateur, la surexposition. On ne prend pas ces icônes dans une librairie générique.
- Les icônes système (réglages, retour, partage) peuvent venir d'un set neutre (Phosphor, poids « regular ») harmonisé au trait 1.75.
- Une icône n'est jamais rouge sauf si elle porte une gravité critique.

---

## 9. Imagerie et illustration

- **Photos réelles floutées par défaut**, révélées par action explicite. Le flou n'est pas de la pudeur : c'est la protection contre le choc en public et le regard par-dessus l'épaule.
- Motif récurrent : **le négatif et la planche-contact**. Les grilles de résultats reprennent l'esthétique du contact sheet — vignettes numérotées en mono, bordure fine, annotation au coin.
- Illustrations d'onboarding : traitées comme des **tirages** — monochromes teintés safelight, grain marqué, un seul point de couleur faisceau. Jamais de personnages plats colorés.
- Zéro stock photo souriant. Zéro mascotte.

---

## 10. Système de mouvement

Le mouvement raconte la même histoire que la couleur : révéler doucement, fixer, protéger. Jamais divertir.

### 10.1 Principes

- **Courbes :** entrées en `easeOutExpo` (décélération franche, sensation de « ça se pose »). Transitions en `easeInOutCubic`. La Révélation utilise une courbe custom « développement » : lente au départ, accélération vers la netteté, arrêt net. **Aucun rebond, jamais.**
- **Durées :** instantané 100 ms · micro-interaction 160 ms · transition d'écran 280 ms · Révélation 720 ms · séquence orchestrée 900 ms max.
- **Direction :** les choses émergent (opacité + léger scale 0.98→1 + montée de netteté). Elles ne glissent pas depuis les bords comme des cartes de jeu.

### 10.2 Catalogue des animations clés

| Animation | Déclencheur | Spécification |
|---|---|---|
| Respiration du safelight | Permanente, mode Veille | Opacité 0.04↔0.08, cycle 6 s, `easeInOutSine` |
| Anneau d'enrôlement | Défi liveness validé | Arc qui se remplit 240 ms + haptique légère |
| Propagation du scan | Scan en cours | Anneaux concentriques du centre vers l'extérieur, boucle 2.4 s ; étiquettes de source qui s'allument sur réponse réelle |
| Convergence | Fin de scan | Les points de résultat convergent puis se muent en cartes, 400 ms |
| **La Révélation** | Résultat / score / dossier non critiques | Grain→netteté + onde de safelight, 720 ms, décalage 80 ms entre cartes |
| Montée du cadran | Après action de protection | Compteur animé 600 ms + arc qui se remplit dans la couleur de gravité |
| Bascule Urgence | Gravité critique | Safelight qui s'éteint, fond vers `--chambre-profonde`, 400 ms, arrêt de toute autre animation |
| Fixation | Contenu protégé / retiré | La carte se replie, un voile fixateur menthe la traverse, 320 ms |

### 10.3 Technologie de motion

- **Rive** pour les machines à états complexes et interactives : anneau de scan, Révélation, cadran de score. Piloté par la logique métier via inputs (progression réelle, gravité), pas des animations pré-cuites déconnectées de la donnée.
- **Flutter natif** pour les transitions d'écran et micro-interactions.
- **Règle d'or :** aucune fausse progression. Une barre qui avance correspond à un travail réel. On ne ment jamais sur l'état.

---

## 11. Haptique et son

- **Haptique** — enrôlement validé : léger. Jalon franchi : moyen, unique. Action primaire : léger au tap. **Détection critique : aucune haptique** (on ne « célèbre » pas une menace). **Mode Urgence : haptique entièrement désactivée.**
- **Son** — silence par défaut. Option unique : un « clic » doux et sourd, façon obturateur/agrandisseur, à la confirmation de protection. Désactivable. **Jamais aucun son en mode Urgence.**

---

## 12. Bibliothèque de composants

### 12.1 Bouton principal — « Le Faisceau »
Fond `--faisceau`, texte `--argent`, rayon 14, hauteur 54, graisse 560. Pressé : dégradé Faisceau + scale 0.98 + halo diffus. Désactivé : `--bac-haut`, texte `--brume-basse`. Toujours pleine largeur en action primaire d'écran, ancré bas.

### 12.2 Bouton secondaire
Contour 1.5 px `--brume-basse`, texte `--argent`, fond transparent. Pour les actions non engageantes.

### 12.3 Carte Tirage — le résultat
Le composant signature. Surface `--tirage`, rayon 12, grain 4 %, élévation 2. Contient :
- Aperçu **flouté par défaut**, bouton *Révéler* explicite au centre.
- En-tête mono : `DOMAINE.COM · 12 JUIN 2026` en `--tirage-brume`.
- Indice de similarité en mono, avec micro-jauge.
- Puce de gravité (voir 12.5).
- **Une seule action primaire** : *Signaler* / *Surveiller* / *Ignorer*.
- Numéro de vignette au coin supérieur gauche, façon planche-contact (`#03`).

### 12.4 Cadran de vulnérabilité — le héros de l'accueil
Anneau circulaire, chiffre central en Bricolage 680, tabulaire. L'arc se remplit dans la couleur correspondant au niveau (surexposition → safelight → fixateur selon le score). Sous le chiffre, le statut (Exposé / Couvert / Protégé / Blindé) en micro capitales. Au chargement : Révélation + compteur animé. Tap → détail des composantes du score.

### 12.5 Puce de gravité
Pastille + label, rayon 999, 13 px.
- Bénin → `--brume`, fond `--bac-haut`
- À surveiller → `--safelight`
- Préoccupant → `--safelight-braise`
- Critique → `--surexposition`, léger halo

### 12.6 Feuille modale (bottom sheet)
Surface `--bac`, coins supérieurs rayon 20, poignée 36 px, arrière-plan `--chambre` flouté 20. Monte en `easeOutExpo` 280 ms.

### 12.7 Champ de saisie
Fond `--bac`, bordure basse 1.5 px `--brume-basse` → `--faisceau` au focus. Label flottant. Erreur : bordure `--surexposition`, message factuel dessous, jamais d'excuse.

### 12.8 Barre de navigation
3 à 4 destinations, sur `--bac` flouté. Icône active teintée `--faisceau` avec un point safelight dessous. **Masquée intégralement en mode Urgence.**

### 12.9 Composants du Couloir d'urgence
Voir section 13.2. Ils forment une famille à part : plein écran, une action, aucun chrome.

---

## 13. Les deux modes — spécification complète

C'est la vraie innovation UX de liZio, et le cœur de ce document. Un même système, deux tempéraments radicalement opposés selon l'état émotionnel de la personne.

### 13.1 Mode Veille (par défaut)

L'utilisateur va bien : il vérifie, comprend, progresse, se protège. Tout le raffinement vit ici.

| Dimension | Traitement |
|---|---|
| Lumière | Safelight ambré qui respire |
| Mouvement | Système complet, Révélations, micro-interactions |
| Densité | Cartes multiples, planche-contact, cadran, quêtes |
| Haptique | Micro-retours fréquents |
| Ton | Chaleureux, encourageant, jamais anxiogène |

### 13.2 Mode Urgence

L'utilisateur vient de découvrir une image intime diffusée, un faux profil, un deepfake. Il est sidéré. **L'interface devient un couloir.**

| Dimension | Traitement |
|---|---|
| Lumière | Safelight éteint, fond `--chambre-profonde`, neutre froid |
| Mouvement | Fondus 120 ms uniquement. **Aucun autre mouvement.** |
| Densité | **Une action par écran.** Rien d'autre à l'écran |
| Navigation | Barre masquée, retour arrière désactivé, progression linéaire imposée |
| Typographie | Plus grande, plus aérée, contraste AAA |
| Haptique | Désactivée |
| Son | Aucun |
| Gamification | Totalement masquée |
| Paywall | **Totalement désactivé** — aucun écran de paiement possible |
| Notifications | Suspendues 72 h |
| Sortie | Un unique bouton discret « Je vais mieux » qui restaure le mode Veille |

**Déclenchement :** manuel (bouton permanent, jamais enterré) ou automatique (résultat classé critique). En automatique, la Révélation est court-circuitée : fondu direct vers le couloir.

**Composants du couloir :** titre en Display, un paragraphe court et factuel, une action pleine largeur. Fond uni, aucune carte, aucun ornement. Le seul mouvement toléré est la barre de progression réelle des 5 étapes.

### 13.3 La transition entre modes

C'est un moment de design à part entière. Le passage en Urgence dure 400 ms : le safelight s'éteint comme une braise, la pièce s'assombrit, tout mouvement se fige. Le retour en Veille est plus lent (700 ms) et doux : le safelight se rallume progressivement, comme on rouvre les yeux. On respire à nouveau.

---

## 14. Écrans signatures — le parcours

Description des moments forts, avec le « wow » explicité.

### 14.1 Onboarding

**Promesse.** Fond chambre, un tirage monochrome qui achève de se développer au chargement (la Révélation, première impression). Une phrase en Display : *« Des photos de toi circulent peut-être. liZio te dit où — et les fait retirer. »* Un bouton Faisceau : *Commencer*.

**Le Pacte.** L'écran le plus important. Trois cartes empilées qui se déplient une à une, énonçant les trois lois en langage direct : *tu ne cherches que ton propre visage · ton visage ne quitte jamais ton téléphone · on ne garde aucune photo.* Case à cocher explicite, horodatée (preuve de consentement éclairé). Le ton est franc, adulte, jamais infantilisant.

**Enrôlement.** Cadre de capture centré, safelight qui pulse doucement autour. Défis affichés en temps réel (*tourne la tête · cligne des yeux*), anneau de progression qui se remplit, haptique à chaque défi validé. À la fin, l'anneau se ferme et se fixe en menthe.

**Premier scan offert.** Lancement immédiat. On ne demande jamais de payer avant d'avoir montré la valeur.

### 14.2 L'Accueil

Le cadran de vulnérabilité domine le tiers supérieur, safelight qui respire dans le coin. En dessous : dernière veille, alertes actives, prochaine quête suggérée. Bouton Urgence discret mais toujours présent en bas. Calme, spacieux, une seule information dominante.

### 14.3 LE Scan — le sommet de l'app

Le moment qui fera les captures d'écran et les pubs. Durée réelle 20–60 s, **mise en scène, pas masquée.** C'est ici que la recherche multi-sources devient visible : l'utilisateur doit *voir* l'étendue de ce qu'on inspecte pour lui. C'est la démonstration de valeur du produit.

**Choréographie :**
1. Le visage capturé se réduit en un disque lumineux central. Sous le disque, en mono : *On cherche où **tu** apparais.*
2. Des anneaux concentriques se propagent vers l'extérieur dans le dégradé Faisceau. Chaque anneau porte une **famille de sources** qui s'allume au moment où elle répond réellement.
3. Les correspondances trouvées apparaissent en points lumineux sur les anneaux, positionnés par gravité (centre = critique).
4. À la fin, les points convergent et se muent en cartes.

**Les familles de sources affichées** (dans l'ordre de propagation, du plus proche au plus large) :

| Anneau | Étiquette affichée | Ce qu'on interroge réellement |
|---|---|---|
| 1 | Web ouvert | Pages publiques, blogs, forums, sites d'actualité |
| 2 | Réseaux sociaux publics | Profils et publications **publics** (Facebook, Instagram, TikTok, X en accès ouvert) |
| 3 | Index d'images inversées | TinEye, Google Vision — republications, recadrages, copies |
| 4 | Surfaces à risque | Sites de rediffusion connus, agrégateurs de faux profils, canaux publics |
| 5 | Veille nom & pseudo | Mentions de ton nom et de tes identifiants sur sources publiques |

**Deux règles absolues, héritées du principe « on ne ment jamais sur l'état » :**

- **Aucune source fictive.** Une étiquette ne s'allume que sur une réponse réelle de la source correspondante. Si une source est indisponible, son anneau reste éteint et grisé — on ne simule pas une recherche qui n'a pas eu lieu.
- **Le mot « public » est visible.** Sur les réseaux sociaux, l'étiquette précise toujours « publics ». liZio n'entre jamais dans un compte privé, et le design le dit. Cette honnêteté est un argument de confiance, pas une limite à cacher.

**Le compteur de portée.** Au fil du scan, un chiffre monte en Display : *« 2,3 millions de pages inspectées »*. Il matérialise l'ampleur du travail et justifie à lui seul la valeur perçue de l'abonnement.

**Le champ de plateformes flottantes.** Autour des anneaux dérivent des pastilles nommant les plateformes réellement interrogées (`facebook.com`, `instagram.com`, `tiktok.com`, `x.com`, `youtube.com`, canaux publics, forums & blogs). Elles flottent lentement sur trois plans de profondeur — les lointaines plus petites et légèrement floutées, les proches nettes — ce qui crée une parallaxe et donne du volume à la scène. Chaque pastille **s'allume au moment où sa famille de sources répond**, avec un décalage de 110 ms entre pastilles d'une même famille : on voit littéralement le filet se refermer.

Trois règles sur ce champ :

- **Pastilles nominatives, pas logos.** On affiche le nom de domaine avec un point de couleur, jamais la marque graphique. Reproduire les logos de Meta, TikTok ou X dans un produit de surveillance **suggère un partenariat ou une approbation** qui n'existe pas — c'est un risque juridique réel et activement défendu par ces sociétés. La mention du nom relève de l'usage nominatif, bien plus sûr. Si le conseil juridique valide plus tard l'usage de logos sous licence, le composant est prévu pour les accueillir sans changement de mise en page.
- **Aucune plateforme chiffrée ou privée.** WhatsApp, Signal, Telegram en messagerie privée n'apparaissent **jamais** — liZio n'y a pas accès et ne doit pas laisser croire le contraire. Seuls les canaux et groupes **publics** figurent, et l'étiquette le dit.
- **Aucune nomination des sites de rediffusion.** Les surfaces à risque restent désignées génériquement (« sites de rediffusion », « agrégateurs de faux profils »). Nommer ces sites dans l'interface, c'est en faire la publicité auprès d'un public vulnérable.

C'est hypnotique, lent, maîtrisé. Ça ressemble à un tirage en train de se faire. Ça inspire confiance parce que ça montre honnêtement l'étendue de ce qu'on fait pour la personne.

### 14.4 Résultats — la planche-contact

Les cartes Tirage arrivent en **Révélation** échelonnée (80 ms de décalage), comme des tirages qui sèchent sur un fil. Grille type planche-contact, vignettes numérotées en mono, floutées par défaut. En haut, un résumé sobre : *3 correspondances · 1 à surveiller.* Aucune dramatisation.

Si un résultat est critique : pas de Révélation, bascule directe en Urgence.

### 14.5 Détail d'un résultat
Le tirage en grand, révélable. Source, date, similarité, gravité, historique de détection. Trois actions claires. Explication en une phrase de l'agent de qualification (*« Détecté sur un agrégateur connu de faux profils »*).

### 14.6 Le Couloir d'urgence — 5 étapes
Un écran par étape, aucune navigation latérale.
1. **Respire.** Trois faits : ce n'est pas ta faute · c'est illégal · ça se retire.
2. **On fige la preuve.** Génération du dossier horodaté, progression réelle.
3. **On bloque la rediffusion.** Mécanisme de hash expliqué, consentement, envoi de l'empreinte.
4. **On demande le retrait.** Signalements générés, envoyés, numéro de suivi.
5. **Et après.** Recours légal local, associations, procédure. Aucune proposition commerciale ici.

### 14.7 Le Dossier de preuve
Se génère en Révélation. Rendu façon document officiel : mono partout pour les données (hash SHA-256, horodatage, URL), typographie soignée, sobre, crédible. C'est un objet dont on est fier de disposer face à un avocat.

---

## 15. Catalogue de micro-interactions

- **Révéler un aperçu :** le flou se dissipe en 200 ms comme une mise au point d'objectif.
- **Tap sur action primaire :** scale 0.98 + halo faisceau bref.
- **Pull-to-refresh de la veille :** un mini-anneau de scan, pas un spinner générique.
- **Basculer un compte en privé (quête) :** l'icône passe de brume à fixateur avec un voile menthe.
- **Score qui remonte :** le chiffre s'incrémente, l'arc se remplit, une pulsation safelight unique.
- **Chargement long :** anneau de scan miniature, jamais un spinner système.

---

## 16. États système

- **Vide (aucune correspondance) :** une bonne nouvelle, pas un écran triste. *« Rien ne circule. Ton image est sous contrôle. »* Illustration tirage clair, ton fixateur. Une invitation : activer la veille.
- **Chargement :** anneau de scan, messages factuels de progression réelle.
- **Erreur :** dans la voix de l'interface, jamais d'excuse. *« La source n'a pas répondu. On réessaie dans un instant. »* Explique ce qui s'est passé et l'issue.
- **Hors ligne :** l'enrôlement et la vérification fonctionnent localement ; on l'indique. Le scan attend le réseau, sans dramatiser.
- **Succès :** fixation menthe, sobre. On ne fait pas la fête sur ce produit.

---

## 17. Accessibilité et plancher de performance

Non négociable — c'est la définition de « fini ».

- Contraste **AA partout, AAA sur tout le parcours d'urgence.**
- `prefers-reduced-motion` : Révélation et anneaux dégradent en fondus 120 ms. Le safelight cesse de respirer.
- Zones tactiles 48 dp, focus clavier visible.
- **Lecteur d'écran couvrant l'intégralité du couloir d'urgence** — c'est là qu'on en a le plus besoin.
- Grain, halo, safelight sont décoratifs : ils se retirent proprement sans casser la lisibilité.
- **Fonctionne sur Android d'entrée de gamme et en 3G.** C'est le parc réel du marché cible. Les animations Rive ont un fallback statique ; rien de bloquant ne dépend d'une animation.
- Tailles de police système respectées jusqu'à +200 % sans casse de mise en page.

---

## 18. Surface marketing — l'esthétique comme acquisition

Puisque l'esthétique porte la stratégie, on la conçoit pour les stores et les réseaux dès le départ.

- **Icône d'app :** un point de safelight ambré émergeant d'un carré bleu-nuit — une lumière qui protège dans le noir. Pas d'œil, pas de cadenas. Reconnaissable en petit, mystérieuse en grand.
- **Captures du store :** chorégraphiées comme une histoire — le Pacte, LE scan en pleine propagation, la planche-contact révélée, le cadran Blindé. Fond chambre constant, une phrase par écran en Display.
- **Boucle héros de 6 s pour les pubs :** la Révélation d'un résultat, du grain vers la netteté, avec l'onde de safelight. C'est le plan qui vend le produit sans dire un mot.
- **Cohérence totale** entre l'app, le site, les stores : même chambre, même safelight, même grain. La marque, c'est la lumière.

---

## 19. Handoff — de la maquette au code

- **Tokens** livrés en JSON + variables CSS + thème Flutter (`ThemeData` + extensions). Une seule source de vérité, nommée selon la sémantique chimique.
- **Animations signatures** en fichiers Rive versionnés, pilotés par inputs métier (progression, gravité, mode).
- **Ordre de construction :** (1) tokens + typographie + grain + safelight ; (2) composants de base (Faisceau, carte Tirage, cadran, puces) ; (3) parcours Veille ; (4) LE scan + Révélation ; (5) mode Urgence et sa transition ; (6) états, accessibilité, réduction de mouvement.
- **Critère de recette design :** un écran n'est « fini » que s'il tient en mode réduit-mouvement, en AAA sur l'urgence, sur un Android à 40 000 FCFA, et en 3G.

---

## 20. Contexte camerounais et africain

C'est ce qui fait la différence entre une app faite *ici* et un produit occidental qu'on aurait traduit. Chaque point ci-dessous est une contrainte de design, pas une note culturelle.

### 20.1 Le parc réel — Android d'entrée de gamme, données chères

- **On conçoit pour un Android à 40 000 FCFA d'abord**, pas pour un flagship. Poids de l'app maîtrisé, démarrage rapide, animations Rive avec fallback statique systématique. Le safelight est un dégradé CSS léger, pas une vidéo.
- **La donnée coûte cher, et l'utilisateur le sait à la seconde près.** On en fait une fonctionnalité, pas une gêne :
  - Deux modes de scan explicites : **Scan léger** (optimisé données mobiles, aperçus basse résolution) et **Scan complet** (recommandé en WiFi).
  - Un **compteur de données** visible avant et pendant le scan : *« Ce scan complet consommera environ 4 Mo. »* La transparence sur les Mo est un signe de respect, et un différenciateur.
  - Un badge discret **« économe en données »** sur les écrans concernés.
- **Connectivité intermittente.** Le scan reprend là où il s'est arrêté après une coupure, sans repartir de zéro. L'enrôlement et la vérification fonctionnent hors ligne (biométrie locale) — on l'indique clairement, c'est rassurant.
- **Batterie.** Aucune animation lourde en boucle continue. Le safelight respire en CSS, pas en calcul GPU.

### 20.2 Paiement — Mobile Money d'abord, pas la carte

- **MTN MoMo et Orange Money sont le défaut, la carte est l'exception.** Le flux de paiement est pensé pour un utilisateur MoMo, pas adapté depuis un flux carte.
- **Gérer le paiement en attente comme un état de première classe.** Les transactions MoMo traînent, expirent, échouent bien plus souvent qu'une carte. Un écran d'attente clair (*« Confirme sur ton téléphone… »*), une reprise automatique, une période de grâce de 72 h qui maintient l'accès pendant qu'un paiement se règle. Jamais de porte qui claque sur un timeout réseau.
- **Micro-paiement à l'unité, en plus de l'abonnement.** Les revenus sont souvent irréguliers ; l'abonnement mensuel n'est pas le seul modèle. On propose le **scan à l'unité** (petit montant, ex. 100–200 FCFA) et la recharge par petits paliers. On paie ce qu'on peut, quand on peut.
- Montants en **FCFA**, indexés par pays (CEMAC, puis UEMOA).

### 20.3 Discrétion et pudeur — non négociable ici

Le partage de téléphone est courant, et le sujet (images intimes, réputation) porte une forte charge de honte. La discrétion n'est pas une option premium, c'est une exigence de base.

- **Verrou d'app obligatoire** dès la première ouverture : PIN ou biométrie. On n'ouvre jamais liZio par accident dans les mains d'un tiers.
- **Mode discret** optionnel : icône et nom d'app neutres sur l'écran d'accueil (ex. une icône utilitaire anodine), pour qui ne veut pas que liZio soit visible sur son téléphone.
- **Masquage rapide** : un geste ferme instantanément vers un écran neutre si quelqu'un s'approche.
- **Notifications aveugles** : jamais de détail dans une notification. *« liZio · nouvelle activité »*, jamais *« 2 photos intimes détectées »*. Ce qui s'affiche sur un écran verrouillé ne doit rien révéler.
- **Ton non-jugeant, partout.** Aucune formulation qui pourrait faire sentir à la personne qu'elle est responsable de ce qui lui arrive.

### 20.4 Langue et registre

- **Bilingue français / anglais dès le lancement** — le Cameroun est bilingue, et l'anglophone ne doit pas se sentir de seconde zone.
- Le **marketing** peut jouer le camfranglais ou le pidgin pour la proximité ; **l'app, elle, reste limpide** — sur un sujet aussi sensible et dans des états de stress, la clarté prime sur la connivence.
- Registre direct, chaleureux, adulte. La **défiance envers les institutions est réelle** : liZio doit bâtir sa propre crédibilité, phrase après phrase, au lieu de la présupposer.

### 20.5 Ancrage local et confiance

- **Références légales locales visibles** : la loi camerounaise n° 2024/017, l'APDP, l'ANTIC. Voir que le produit connaît *le droit d'ici* rassure massivement.
- **Partenariats avec les associations locales** d'aide aux victimes de cyberviolence : crédibilité, orientation, et flux d'utilisateurs qualifiés. Leur logo dans l'app vaut mille arguments.
- **Représentation juste, sans folklore.** Les illustrations et visages d'onboarding montrent des personnes noires, des peaux foncées, des contextes locaux réels. Mais **l'africanité ne passe pas par la décoration ethnique** — pas de motifs « tribaux » plaqués, pas de kente en fond, pas de coucher de soleil sur la savane. Elle passe par la justesse de la représentation, la langue, le paiement et le contexte. Le design reste la chambre noire, sobre et universelle.
- **« Protéger un proche » est un levier culturel majeur.** Protéger sa sœur, sa fille, résonne plus fort que se protéger soi-même. Le parcours de parrainage doit l'exploiter avec tact.

### 20.6 Équité de la reconnaissance faciale — un enjeu de design ici plus qu'ailleurs

Les modèles de reconnaissance faciale sous-performent notoirement sur les peaux foncées, surtout en basse lumière. Sur ce marché, ce n'est pas un détail éthique lointain : c'est **la qualité perçue du produit au quotidien**.

Conséquences de design, toutes obligatoires :
- **Guidage lumière bienveillant à l'enrôlement** : *« Place-toi face à une source de lumière »*, avec un indicateur de luminosité en temps réel qui devient vert quand c'est bon.
- **Reprise sans culpabilisation.** Si la détection peine, on ne dit jamais « échec » ni « visage non reconnu ». On dit *« On y est presque — rapproche-toi de la lumière »*. La personne n'est jamais en faute.
- **Seuils calibrés sur la population cible**, pas sur des jeux de données occidentaux. À tester explicitement sur peaux foncées avant tout lancement (rappel de la section technique : c'est un point de recette).
- **Multiples angles à l'enrôlement** pour construire un gabarit robuste malgré des conditions de lumière difficiles.

Un produit de reconnaissance faciale qui marche mal sur les visages de ses utilisateurs, sur ce marché, est mort-né. Cette section est aussi critique que le design lui-même.

---

## Annexe — pourquoi ce design est « époustouflant » en 2026, et pas juste joli

1. **Une métaphore qui structure tout.** La chambre noire n'est pas un thème posé par-dessus : elle donne un sens à chaque couleur, chaque mouvement, chaque mot. C'est ce qui distingue un design mémorable d'un joli template.
2. **Deux lumières, pas un accent fluo.** Le froid du faisceau et le chaud du safelight, sur des tirages clairs qui flottent dans le noir. On échappe au cliché « dark mode + néon » qui sature les apps IA de 2026.
3. **Le mouvement raconte le produit.** Tout se révèle comme un tirage. La signature est unique et impossible à copier sans copier l'idée entière.
4. **La retenue comme signe de luxe.** Un seul dégradé, un seul moment d'effort d'animation, le rouge rationné, aucune fête. La sobriété est ce qui fait premium — et ce qui rend le produit supportable dans la détresse.
5. **La beauté au service de la confiance.** Sur ce sujet, un design qui impressionne mais inquiète a échoué. liZio impressionne *en rassurant*. C'est la seule esthétique qui vend ce produit.

---

*Document de référence design. À faire vivre en maquettes Figma puis en composants Flutter/Rive. Chaque décision ci-dessus est un choix, pas un défaut — si un écran ressemble à ce qu'on ferait pour n'importe quelle app, c'est qu'il faut le reprendre.*
