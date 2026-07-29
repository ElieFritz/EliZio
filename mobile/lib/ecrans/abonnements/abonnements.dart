import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/service_lizio.dart';
import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';

/// Plans (§9.1). Le paywall porte sur la fréquence de veille et le volume de
/// retraits, jamais sur la visibilité des résultats. Cet écran n'est JAMAIS
/// atteignable pendant un protocole d'urgence (§9.2) — garde ci-dessous.
class EcranAbonnements extends StatelessWidget {
  const EcranAbonnements({super.key});

  static const _plans = [
    ('gratuit', 'Gratuit', 0, '1 scan par mois, résultats complets, Mode Urgence illimité'),
    ('essentiel', 'Essentiel', 2500, 'Veille hebdomadaire, alertes, 3 dossiers de preuve par mois'),
    ('protection', 'Protection', 7500,
        'Veille quotidienne, retraits illimités, veille nom et pseudonymes'),
    ('famille', 'Famille', 15000, '5 profils sous plan Protection, tableau de bord familial'),
  ];

  @override
  Widget build(BuildContext context) {
    // Aucune proposition commerciale en Mode Urgence, sans exception.
    if (context.watch<EtatApp>().enUrgence) {
      return Scaffold(
        appBar: AppBar(backgroundColor: Colors.transparent),
        body: Center(
          child: Text('Pas maintenant.\nOn s\'occupe d\'abord de toi.',
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.titleMedium),
        ),
      );
    }

    return Scaffold(
      appBar: AppBar(title: const Text('Plans'), backgroundColor: Colors.transparent),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          for (final (code, nom, prix, description) in _plans)
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                            child: Text(nom,
                                style: Theme.of(context).textTheme.titleMedium)),
                        Text(
                          prix == 0 ? 'Gratuit' : '$prix FCFA/mois',
                          style: Theme.of(context)
                              .textTheme
                              .bodyMedium
                              ?.copyWith(color: Couleurs.faisceau),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    Text(description, style: Theme.of(context).textTheme.bodySmall),
                    if (prix > 0) ...[
                      const SizedBox(height: 8),
                      Align(
                        alignment: Alignment.centerRight,
                        child: FilledButton(
                          key: Key('choisir-$code'),
                          onPressed: () => _souscrire(context, code),
                          child: const Text('Choisir'),
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ),
          const SizedBox(height: 8),
          Text(
            'Annuel à −25 %. Le Mode Urgence reste gratuit, sans condition, à vie.',
            style: Theme.of(context).textTheme.bodySmall,
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  Future<void> _souscrire(BuildContext context, String plan) async {
    final moyen = await showModalBottomSheet<String>(
      context: context,
      builder: (_) => SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Padding(padding: EdgeInsets.all(16), child: Text('Payer avec…')),
            for (final (code, nom) in const [
              ('mtn_momo', 'MTN Mobile Money'),
              ('orange_money', 'Orange Money'),
              ('carte', 'Carte bancaire'),
            ])
              ListTile(
                key: Key('moyen-$code'),
                title: Text(nom),
                onTap: () => Navigator.of(context).pop(code),
              ),
          ],
        ),
      ),
    );
    if (moyen == null || !context.mounted) return;
    await context.read<ServiceLizio>().souscrire(plan, moyen);
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
      content: Text('Paiement initié — l\'activation suit la confirmation.'),
    ));
  }
}
