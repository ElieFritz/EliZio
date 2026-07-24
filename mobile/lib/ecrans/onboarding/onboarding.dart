import 'package:flutter/material.dart';

import '../../theme/couleurs.dart';
import '../compte/connexion.dart';
import '../scan/scan_en_cours.dart';

/// Onboarding en 4 écrans, 60 secondes maximum (§4.1) :
/// Promesse -> Le pacte (les trois lois) -> Enrôlement -> Premier scan offert.
class EcranPromesse extends StatelessWidget {
  const EcranPromesse({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Spacer(),
              Text(
                'Des photos de toi circulent peut-être sans que tu le saches.',
                style: Theme.of(context).textTheme.displaySmall,
              ),
              const SizedBox(height: 16),
              Text(
                'liZio te dit où, et les fait retirer.',
                style: Theme.of(context).textTheme.bodyLarge,
              ),
              const Spacer(),
              FilledButton(
                key: const Key('commencer'),
                style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(56)),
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

/// L'écran le plus important de l'application : les trois lois en langage
/// direct, avec un consentement explicite et horodaté.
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
      appBar: AppBar(title: const Text('Le pacte'), backgroundColor: Colors.transparent),
      body: SafeArea(
        // Défilable : l'écran doit rester lisible sur les appareils d'entrée
        // de gamme du marché cible (§5.5), sans débordement.
        child: ListView(
          padding: const EdgeInsets.all(24),
          children: [
            for (final (titre, corps) in _lois)
              Card(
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
            const SizedBox(height: 16),
            CheckboxListTile(
                key: const Key('consentement'),
                value: _consentement,
                onChanged: (valeur) => setState(() => _consentement = valeur ?? false),
                title: Text("J'ai lu et j'accepte ces trois règles.",
                    style: texte.bodyMedium),
                controlAffinity: ListTileControlAffinity.leading,
              ),
            const SizedBox(height: 8),
            FilledButton(
              style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(56)),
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

/// Enrôlement biométrique (§4.1 écran 3).
///
/// TODO Lot 1 mobile : capture caméra + défis liveness (3 défis aléatoires
/// parmi 8) via `camera` + Google ML Kit (détection de visage), extraction de
/// l'embedding via TFLite (MobileFaceNet), chiffrement par clé Keystore /
/// Secure Enclave (`flutter_secure_storage` + Tink), anneau de progression
/// Rive et retour haptique par défi validé. Le squelette ci-dessous porte le
/// parcours et l'intégration API.
class EcranEnrolement extends StatelessWidget {
  const EcranEnrolement({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Enrôlement'), backgroundColor: Colors.transparent),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Container(
                width: 220,
                height: 220,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  border: Border.all(color: Couleurs.indigo, width: 4),
                ),
                child: const Icon(Icons.face_outlined, size: 96, color: Couleurs.brume),
              ),
              const SizedBox(height: 24),
              Text('Tourne la tête à gauche',
                  style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 8),
              Text('3 défis rapides pour vérifier que c\'est bien toi.',
                  style: Theme.of(context).textTheme.bodySmall),
              const SizedBox(height: 32),
              FilledButton(
                style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(56)),
                // Premier scan offert, lancé immédiatement : ne jamais demander
                // de payer avant d'avoir montré une valeur (§4.1).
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
