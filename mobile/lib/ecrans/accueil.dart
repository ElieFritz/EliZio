import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../etat/etat_app.dart';
import '../theme/couleurs.dart';
import '../widgets/anneau_score.dart';
import '../widgets/carte_resultat.dart';
import '../widgets/revelation.dart';
import 'abonnements/abonnements.dart';
import 'quetes/quetes.dart';
import 'scan/scan_en_cours.dart';
import 'urgence/protocole_urgence.dart';

/// L'Accueil (UI/UX §14.2) : le cadran domine le tiers supérieur, le safelight
/// respire dans le coin (overlay global), une seule information dominante.
/// Le bouton Urgence est discret mais toujours présent en bas (§2).
class EcranAccueil extends StatelessWidget {
  const EcranAccueil({super.key});

  @override
  Widget build(BuildContext context) {
    final etat = context.watch<EtatApp>();
    final texte = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(title: const Text('liZio')),
      body: ListView(
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
        children: [
          // Au chargement : Révélation du cadran (§12.4).
          Revelation(
            child: AnneauScore(valeur: etat.score, statut: etat.statutScore),
          ),
          const SizedBox(height: 20),
          FilledButton(
            key: const Key('scanner-maintenant'),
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
            // Étiquette de section en micro capitales (§5.3).
            Text('POUR PROGRESSER', style: texte.labelSmall),
            const SizedBox(height: 8),
            // Gamification : visible uniquement en Mode Veille (§13.2).
            for (final action in etat.actions)
              Card(
                child: ListTile(
                  leading:
                      const Icon(Icons.arrow_upward, color: Couleurs.safelight),
                  title: Text(action, style: texte.bodyMedium),
                ),
              ),
            const SizedBox(height: 24),
          ],
          if (etat.correspondances.isNotEmpty) ...[
            Text('PLANCHE-CONTACT', style: texte.labelSmall),
            const SizedBox(height: 8),
            for (final (index, correspondance) in etat.correspondances.indexed)
              CarteResultat(correspondance: correspondance, numero: index + 1),
          ],
        ],
      ),
      bottomNavigationBar: SafeArea(
        child: Container(
          decoration: BoxDecoration(
            // Dégradé de masquage chambre → transparent (§6).
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [
                Couleurs.chambre.withValues(alpha: 0),
                Couleurs.chambre,
              ],
            ),
          ),
          padding: const EdgeInsets.all(20),
          child: FilledButton.icon(
            key: const Key('bouton-urgence'),
            style: FilledButton.styleFrom(
              backgroundColor: Couleurs.bacHaut,
              foregroundColor: Couleurs.argent,
              minimumSize: const Size.fromHeight(54),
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
            icon: const Icon(Icons.spa_outlined, size: 20),
            label: const Text("J'ai besoin d'aide maintenant"),
          ),
        ),
      ),
    );
  }
}
