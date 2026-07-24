import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../etat/etat_app.dart';
import '../theme/couleurs.dart';
import '../widgets/anneau_score.dart';
import '../widgets/carte_resultat.dart';
import 'abonnements/abonnements.dart';
import 'quetes/quetes.dart';
import 'scan/scan_en_cours.dart';
import 'urgence/protocole_urgence.dart';

/// Accueil Mode Veille : score au centre, quêtes, résultats récents, et le
/// bouton Mode Urgence PERMANENT en bas — jamais enterré dans un menu (§2).
class EcranAccueil extends StatelessWidget {
  const EcranAccueil({super.key});

  @override
  Widget build(BuildContext context) {
    final etat = context.watch<EtatApp>();
    return Scaffold(
      appBar: AppBar(
        title: const Text('liZio'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          AnneauScore(valeur: etat.score, statut: etat.statutScore),
          const SizedBox(height: 16),
          FilledButton.tonal(
            key: const Key('scanner-maintenant'),
            style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(48)),
            onPressed: () => Navigator.of(context).push(
                MaterialPageRoute(builder: (_) => const EcranScanEnCours())),
            child: const Text('Scanner maintenant'),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Expanded(
                child: OutlinedButton(
                  key: const Key('vers-quetes'),
                  onPressed: () => Navigator.of(context).push(
                      MaterialPageRoute(builder: (_) => const EcranQuetes())),
                  child: const Text('Quêtes'),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: OutlinedButton(
                  key: const Key('vers-plans'),
                  onPressed: () => Navigator.of(context).push(
                      MaterialPageRoute(builder: (_) => const EcranAbonnements())),
                  child: const Text('Plans'),
                ),
              ),
            ],
          ),
          const SizedBox(height: 24),
          if (etat.actions.isNotEmpty) ...[
            Text('Pour progresser', style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            // Gamification : visible uniquement en Mode Veille (§2).
            for (final action in etat.actions)
              Card(
                child: ListTile(
                  leading: const Icon(Icons.arrow_upward, color: Couleurs.menthe),
                  title: Text(action,
                      style: Theme.of(context).textTheme.bodyMedium),
                ),
              ),
            const SizedBox(height: 24),
          ],
          if (etat.correspondances.isNotEmpty) ...[
            Text('Correspondances', style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            for (final correspondance in etat.correspondances)
              CarteResultat(correspondance: correspondance),
          ],
        ],
      ),
      bottomNavigationBar: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: FilledButton.icon(
            key: const Key('bouton-urgence'),
            style: FilledButton.styleFrom(
              backgroundColor: Couleurs.nuit,
              foregroundColor: Couleurs.argent,
              minimumSize: const Size.fromHeight(56),
            ),
            onPressed: () {
              context.read<EtatApp>().basculerEnUrgence();
              Navigator.of(context).push(
                PageRouteBuilder(
                  pageBuilder: (_, _, _) => const EcranProtocoleUrgence(),
                  transitionsBuilder: (_, animation, _, enfant) =>
                      FadeTransition(opacity: animation, child: enfant),
                  transitionDuration: const Duration(milliseconds: 400),
                ),
              );
            },
            icon: const Icon(Icons.shield_outlined),
            label: const Text("J'ai besoin d'aide maintenant"),
          ),
        ),
      ),
    );
  }
}
