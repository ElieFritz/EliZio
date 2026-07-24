import 'package:flutter/material.dart';

import '../etat/etat_app.dart';
import '../theme/couleurs.dart';

/// Carte de correspondance (§4.3) : aperçu flouté par défaut avec bouton
/// « Révéler » explicite, badge de gravité, une action primaire unique.
class CarteResultat extends StatefulWidget {
  const CarteResultat({super.key, required this.correspondance, this.surAction});

  final Correspondance correspondance;

  /// Si fournie, la carte affiche son action primaire unique (§4.3) :
  /// `signaler`, `surveille` ou `ignore` selon la gravité.
  final void Function(String action)? surAction;

  @override
  State<CarteResultat> createState() => _CarteResultatEtat();
}

class _CarteResultatEtat extends State<CarteResultat> {
  bool _revele = false;

  @override
  Widget build(BuildContext context) {
    final c = widget.correspondance;
    final texte = Theme.of(context).textTheme;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                  decoration: BoxDecoration(
                    color: Couleurs.parGravite(c.gravite).withValues(alpha: 0.15),
                    borderRadius: BorderRadius.circular(999),
                  ),
                  child: Text(
                    c.gravite,
                    style: texte.bodySmall
                        ?.copyWith(color: Couleurs.parGravite(c.gravite)),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(child: Text(c.domaine, style: texte.bodySmall)),
              ],
            ),
            const SizedBox(height: 12),
            // Le floutage n'est pas de la pudeur : protection contre le choc en
            // public et le regard par-dessus l'épaule (§4.3). L'aperçu est
            // chargé depuis la source d'origine à la demande, jamais du serveur.
            if (_revele)
              Text(c.urlSource, style: texte.bodyMedium)
            else
              Row(
                children: [
                  const Icon(Icons.blur_on, color: Couleurs.brume),
                  const SizedBox(width: 8),
                  Expanded(child: Text('Aperçu masqué', style: texte.bodySmall)),
                  TextButton(
                    onPressed: () => setState(() => _revele = true),
                    child: const Text('Révéler'),
                  ),
                ],
              ),
            const SizedBox(height: 8),
            Text(c.justification, style: texte.bodySmall),
            if (widget.surAction != null) ...[
              const SizedBox(height: 8),
              _rangeeActions(c),
            ],
          ],
        ),
      ),
    );
  }

  Widget _rangeeActions(Correspondance c) {
    if (c.statut != 'nouveau') {
      final (libelle, couleur) = switch (c.statut) {
        'signale' => ('Signalement envoyé', Couleurs.safelight),
        'surveille' => ('Sous surveillance', Couleurs.brume),
        'retire' => ('Retiré', Couleurs.menthe),
        _ => ('Ignoré', Couleurs.brume),
      };
      return Align(
        alignment: Alignment.centerRight,
        child: Text(libelle,
            style: TextStyle(color: couleur, fontSize: 13)),
      );
    }
    // Une action primaire unique, choisie par gravité (§4.3).
    final (action, libelle) = switch (c.gravite) {
      'critique' || 'preoccupant' => ('signaler', 'Signaler'),
      'surveiller' => ('surveille', 'Surveiller'),
      _ => ('ignore', 'Ignorer'),
    };
    return Row(
      mainAxisAlignment: MainAxisAlignment.end,
      children: [
        if (action != 'ignore')
          TextButton(
            key: Key('ignorer-${c.id}'),
            onPressed: () => widget.surAction!('ignore'),
            child: const Text('Ignorer', style: TextStyle(color: Couleurs.brume)),
          ),
        FilledButton(
          key: Key('action-${c.id}'),
          onPressed: () => widget.surAction!(action),
          child: Text(libelle),
        ),
      ],
    );
  }
}
