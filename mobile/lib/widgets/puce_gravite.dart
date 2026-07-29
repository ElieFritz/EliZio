import 'package:flutter/material.dart';

import '../theme/couleurs.dart';

/// Puce de gravité (UI/UX §12.5) : pastille + label, rayon 999.
/// Critique porte un léger halo — c'est la seule à briller.
class PuceGravite extends StatelessWidget {
  const PuceGravite({super.key, required this.gravite});

  final String gravite;

  static const _libelles = {
    'benin': 'bénin',
    'surveiller': 'à surveiller',
    'preoccupant': 'préoccupant',
    'critique': 'critique',
  };

  @override
  Widget build(BuildContext context) {
    final couleur = Couleurs.parGravite(gravite);
    final estBenin = gravite == 'benin';
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: estBenin ? Couleurs.bacHaut : couleur.withValues(alpha: 0.14),
        borderRadius: BorderRadius.circular(999),
        boxShadow: gravite == 'critique'
            ? [
                BoxShadow(
                  color: Couleurs.surexposition.withValues(alpha: 0.35),
                  blurRadius: 12,
                ),
              ]
            : null,
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 6,
            height: 6,
            decoration: BoxDecoration(color: couleur, shape: BoxShape.circle),
          ),
          const SizedBox(width: 6),
          Text(
            _libelles[gravite] ?? gravite,
            style: TextStyle(fontSize: 13, color: couleur),
          ),
        ],
      ),
    );
  }
}
