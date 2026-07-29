import 'package:flutter/material.dart';

import '../../theme/couleurs.dart';
import '../../theme/themes.dart';
import '../../widgets/grain.dart';
import '../../widgets/revelation.dart';
import '../compte/connexion.dart';
import '../scan/scan_en_cours.dart';

/// Onboarding (UI/UX §14.1) :
/// Promesse → Le Pacte → Téléphone/OTP → Enrôlement → Premier scan offert.

/// Promesse : fond chambre, un tirage monochrome qui achève de se développer
/// au chargement — la Révélation comme première impression.
class EcranPromesse extends StatelessWidget {
  const EcranPromesse({super.key});

  @override
  Widget build(BuildContext context) {
    final texte = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Spacer(),
              // Le tirage d'ouverture : monochrome teinté safelight, grain
              // marqué, un seul point de couleur faisceau (§9).
              Center(
                child: Revelation(
                  child: Container(
                    width: 200,
                    height: 240,
                    decoration: BoxDecoration(
                      color: Couleurs.tirage,
                      borderRadius: BorderRadius.circular(12),
                      boxShadow: const [
                        BoxShadow(
                            color: Color(0x8C000000),
                            blurRadius: 48,
                            offset: Offset(0, 16)),
                      ],
                    ),
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(12),
                      child: Stack(
                        alignment: Alignment.center,
                        children: [
                          const Positioned.fill(
                              child: Grain(opacite: 0.06, sombre: true)),
                          Icon(Icons.portrait,
                              size: 96,
                              color:
                                  Couleurs.safelightBraise.withValues(alpha: 0.5)),
                          Positioned(
                            right: 18,
                            bottom: 18,
                            child: Container(
                              width: 10,
                              height: 10,
                              decoration: const BoxDecoration(
                                color: Couleurs.faisceau,
                                shape: BoxShape.circle,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
              const Spacer(),
              // Titre posé bas à gauche, généreux (§5.3).
              Text('Des photos de toi circulent peut-être.',
                  style: texte.displaySmall),
              const SizedBox(height: 12),
              Text('liZio te dit où — et les fait retirer.',
                  style: texte.bodyLarge?.copyWith(color: Couleurs.brume)),
              const SizedBox(height: 24),
              FilledButton(
                key: const Key('commencer'),
                style:
                    FilledButton.styleFrom(minimumSize: const Size.fromHeight(54)),
                onPressed: () => Navigator.of(context).push(
                    MaterialPageRoute(builder: (_) => const EcranPacte())),
                child: const Text('Commencer'),
              ),
            ],
          ),
        ),
      ),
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
