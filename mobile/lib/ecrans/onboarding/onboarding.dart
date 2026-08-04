import 'package:flutter/material.dart';

import '../../theme/couleurs.dart';
import '../../theme/themes.dart';
import '../../widgets/revelation.dart';
import '../compte/connexion.dart';
import '../scan/scan_en_cours.dart';
import 'toiles.dart';

/// Onboarding en trois diapositives plein écran (UI/UX §14.1), chacune posée
/// sur une toile de chambre noire peinte en code — pas de photo stock (§9).
/// Puis : Le Pacte → Téléphone/OTP → Enrôlement → Premier scan offert.

class _Diapo {
  const _Diapo(this.toile, this.etiquette, this.titre, this.corps);
  final CustomPainter toile;
  final String etiquette;
  final String titre;
  final String corps;
}

final _diapos = [
  _Diapo(
    ToileFaisceau(),
    'LA CHAMBRE NOIRE',
    'Des photos de toi circulent peut-être.',
    'Sans que tu le saches — une republication, un faux profil, '
        'un détournement. liZio te dit où.',
  ),
  _Diapo(
    ToileRecherche(),
    'LA RECHERCHE',
    'On cherche partout où c\'est public.',
    'Web ouvert, réseaux sociaux publics, index d\'images inversées. '
        'Jamais dans les comptes privés — et on te le dit.',
  ),
  _Diapo(
    ToileSafelight(),
    'LE SAFELIGHT',
    'Ici, la lumière ne t\'expose pas.',
    'Ta recherche part de ton visage, vérifié en direct, qui ne quitte '
        'jamais ton téléphone. On ne garde aucune photo.',
  ),
];

class EcranOnboarding extends StatefulWidget {
  const EcranOnboarding({super.key});

  @override
  State<EcranOnboarding> createState() => _EcranOnboardingEtat();
}

class _EcranOnboardingEtat extends State<EcranOnboarding> {
  final _controleur = PageController();
  int _page = 0;

  void _suivant() {
    if (_page < _diapos.length - 1) {
      _controleur.animateToPage(
        _page + 1,
        duration: const Duration(milliseconds: 280),
        curve: Curves.easeInOutCubic,
      );
    } else {
      Navigator.of(context)
          .push(MaterialPageRoute(builder: (_) => const EcranPacte()));
    }
  }

  @override
  void dispose() {
    _controleur.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final derniere = _page == _diapos.length - 1;
    return Scaffold(
      body: Stack(
        children: [
          PageView(
            controller: _controleur,
            onPageChanged: (page) => setState(() => _page = page),
            children: [for (final diapo in _diapos) _Diapositive(diapo: diapo)],
          ),
          // Commandes ancrées au pouce, au-dessus de toutes les diapositives.
          Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            child: SafeArea(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        for (var i = 0; i < _diapos.length; i++)
                          AnimatedContainer(
                            duration: const Duration(milliseconds: 160),
                            margin: const EdgeInsets.symmetric(horizontal: 3),
                            width: i == _page ? 18 : 6,
                            height: 6,
                            decoration: BoxDecoration(
                              color: i == _page
                                  ? Couleurs.safelight
                                  : Couleurs.brumeBasse,
                              borderRadius: BorderRadius.circular(999),
                            ),
                          ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    FilledButton(
                      key: const Key('onboarding-suivant'),
                      style: FilledButton.styleFrom(
                          minimumSize: const Size.fromHeight(54)),
                      onPressed: _suivant,
                      child: Text(derniere ? 'Commencer' : 'Continuer'),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Diapositive extends StatelessWidget {
  const _Diapositive({required this.diapo});

  final _Diapo diapo;

  @override
  Widget build(BuildContext context) {
    final texte = Theme.of(context).textTheme;
    return Stack(
      fit: StackFit.expand,
      children: [
        // La toile, rasterisée une fois : statique, légère (§20.1).
        RepaintBoundary(child: CustomPaint(painter: diapo.toile)),
        // Scrim de lisibilité : la pièce s'assombrit vers le texte (AA, §17).
        const DecoratedBox(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              stops: [0.0, 0.45, 1.0],
              colors: [
                Color(0x33070912),
                Color(0x00070912),
                Color(0xE6070912),
              ],
            ),
          ),
        ),
        // Titre posé bas à gauche, généreux (§5.3).
        SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 132),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                Text(diapo.etiquette,
                    style: styleMicro.copyWith(color: Couleurs.safelight)),
                const SizedBox(height: 8),
                Text(diapo.titre, style: texte.displaySmall),
                const SizedBox(height: 12),
                Text(diapo.corps,
                    style: texte.bodyLarge?.copyWith(color: Couleurs.brume)),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

/// Le Pacte — l'écran le plus important : les trois lois en langage direct,
/// consentement explicite horodaté. Ton franc, adulte, jamais infantilisant.
class EcranPacte extends StatefulWidget {
  const EcranPacte({super.key});

  @override
  State<EcranPacte> createState() => _EcranPacteEtat();
}

class _EcranPacteEtat extends State<EcranPacte> {
  bool _consentement = false;

  static const _lois = [
    ('Tu ne peux chercher que ton propre visage.',
        "Chaque recherche exige une capture en direct, comparée à ton visage. "
            "Impossible de chercher quelqu'un d'autre."),
    ('Ton visage ne quitte jamais ton téléphone.',
        'Le calcul se fait sur ton appareil. Le serveur ne voit ni photo, '
            'ni empreinte en clair.'),
    ('On ne garde aucune photo.',
        "Aucune image n'est stockée sur nos serveurs. Aucune. Jamais."),
  ];

  @override
  Widget build(BuildContext context) {
    final texte = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(title: const Text('Le pacte')),
      body: SafeArea(
        // Défilable : lisible sur les appareils d'entrée de gamme (§17).
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: [
            for (final (index, (titre, corps)) in _lois.indexed)
              Revelation(
                index: index,
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(titre, style: texte.titleMedium),
                        const SizedBox(height: 8),
                        Text(corps, style: texte.bodySmall),
                      ],
                    ),
                  ),
                ),
              ),
            const SizedBox(height: 16),
            CheckboxListTile(
              key: const Key('consentement'),
              value: _consentement,
              onChanged: (valeur) =>
                  setState(() => _consentement = valeur ?? false),
              title: Text("J'ai lu et j'accepte ces trois règles.",
                  style: texte.bodyMedium),
              controlAffinity: ListTileControlAffinity.leading,
            ),
            const SizedBox(height: 8),
            FilledButton(
              // Le consentement est horodaté côté serveur à la création du compte.
              onPressed: _consentement
                  ? () => Navigator.of(context).push(
                      MaterialPageRoute(builder: (_) => const EcranTelephone()))
                  : null,
              child: const Text('Continuer'),
            ),
          ],
        ),
      ),
    );
  }
}

/// Enrôlement : cadre de capture centré, safelight qui pulse autour (§14.1).
///
/// TODO Lot 1 mobile : capture caméra + défis liveness via ML Kit, embedding
/// TFLite, chiffrement Keystore, guidage lumière bienveillant avec indicateur
/// temps réel (§20.6 — jamais « échec », jamais « visage non reconnu »).
class EcranEnrolement extends StatelessWidget {
  const EcranEnrolement({super.key});

  @override
  Widget build(BuildContext context) {
    final texte = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(title: const Text('Enrôlement')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Container(
                width: 220,
                height: 220,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  border: Border.all(color: Couleurs.faisceau, width: 3),
                  boxShadow: [
                    BoxShadow(
                      color: Couleurs.safelight.withValues(alpha: 0.12),
                      blurRadius: 48,
                      spreadRadius: 8,
                    ),
                  ],
                ),
                child: const Icon(Icons.face_outlined,
                    size: 96, color: Couleurs.brume),
              ),
              const SizedBox(height: 24),
              Text('Tourne la tête à gauche', style: texte.titleMedium),
              const SizedBox(height: 8),
              Text('Place-toi face à une source de lumière.',
                  style: texte.bodySmall),
              const SizedBox(height: 8),
              Text('3 DÉFIS RAPIDES · TOUT RESTE SUR TON TÉLÉPHONE',
                  style: styleMicro.copyWith(color: Couleurs.brumeBasse)),
              const SizedBox(height: 32),
              FilledButton(
                style:
                    FilledButton.styleFrom(minimumSize: const Size.fromHeight(54)),
                // Premier scan offert, lancé immédiatement : ne jamais demander
                // de payer avant d'avoir montré une valeur (§14.1).
                onPressed: () => Navigator.of(context).pushReplacement(
                    MaterialPageRoute(builder: (_) => const EcranScanEnCours())),
                child: const Text('Lancer mon premier scan'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
