import 'package:flutter/material.dart';

import '../etat/etat_app.dart';
import '../theme/couleurs.dart';
import '../theme/themes.dart';
import 'grain.dart';
import 'puce_gravite.dart';

/// Carte Tirage (UI/UX §12.3) — le composant signature : une surface claire
/// qui flotte dans la pièce sombre, comme un tirage baryté dans le bac.
/// Vignette numérotée façon planche-contact, en-tête mono « donnée
/// vérifiable », aperçu flouté par défaut, une seule action primaire.
class CarteResultat extends StatefulWidget {
  const CarteResultat({
    super.key,
    required this.correspondance,
    this.numero,
    this.surAction,
  });

  final Correspondance correspondance;

  /// Numéro de vignette planche-contact (`#03`).
  final int? numero;

  /// Si fournie, la carte affiche son action primaire unique (§12.3) :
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
    return Container(
      margin: const EdgeInsets.symmetric(vertical: 8),
      decoration: BoxDecoration(
        color: Couleurs.tirage,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Couleurs.tirageOmbre),
        // Le tirage flotte franchement au-dessus de la pièce (§7).
        boxShadow: const [
          BoxShadow(
              color: Color(0x8C000000), blurRadius: 48, offset: Offset(0, 16)),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(12),
        child: Stack(
          children: [
            // Grain plus présent sur les tirages : ce sont de vraies photos (§7).
            const Positioned.fill(child: Grain(opacite: 0.04, sombre: true)),
            Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      if (widget.numero != null) ...[
                        Text(
                          '#${widget.numero.toString().padLeft(2, '0')}',
                          style: styleMono.copyWith(color: Couleurs.tirageBrume),
                        ),
                        const SizedBox(width: 10),
                      ],
                      Expanded(
                        child: Text(
                          '${c.domaine.toUpperCase()} · ${_dateMono()}',
                          style: styleMono.copyWith(color: Couleurs.tirageBrume),
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                      PuceGravite(gravite: c.gravite),
                    ],
                  ),
                  const SizedBox(height: 12),
                  // Aperçu flouté par défaut : protection contre le choc en
                  // public et le regard par-dessus l'épaule (§9). Chargé depuis
                  // la source d'origine, jamais depuis nos serveurs.
                  if (_revele)
                    Text(c.urlSource,
                        style: const TextStyle(
                            fontSize: 15, height: 1.55, color: Couleurs.tirageEncre))
                  else
                    Row(
                      children: [
                        const Icon(Icons.blur_on,
                            size: 20, color: Couleurs.tirageBrume),
                        const SizedBox(width: 8),
                        const Expanded(
                          child: Text('Aperçu masqué',
                              style: TextStyle(
                                  fontSize: 13, color: Couleurs.tirageBrume)),
                        ),
                        TextButton(
                          style: TextButton.styleFrom(
                              foregroundColor: Couleurs.tirageFaisceau),
                          onPressed: () => setState(() => _revele = true),
                          child: const Text('Révéler'),
                        ),
                      ],
                    ),
                  const SizedBox(height: 6),
                  Text(
                    c.justification,
                    style: const TextStyle(
                        fontSize: 13, height: 1.45, color: Couleurs.tirageBrume),
                  ),
                  if (widget.surAction != null) ...[
                    const SizedBox(height: 8),
                    _rangeeActions(c),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  String _dateMono() {
    final maintenant = DateTime.now();
    const mois = [
      'JAN', 'FEV', 'MAR', 'AVR', 'MAI', 'JUN',
      'JUL', 'AOU', 'SEP', 'OCT', 'NOV', 'DEC',
    ];
    return '${maintenant.day} ${mois[maintenant.month - 1]} ${maintenant.year}';
  }

  Widget _rangeeActions(Correspondance c) {
    if (c.statut != 'nouveau') {
      final (libelle, couleur) = switch (c.statut) {
        'signale' => ('Signalement envoyé', Couleurs.safelightBraise),
        'surveille' => ('Sous surveillance', Couleurs.tirageBrume),
        // Fixation : uniquement pour une résolution réelle (§4.5).
        'retire' => ('Retiré', Couleurs.fixateur),
        _ => ('Ignoré', Couleurs.tirageBrume),
      };
      return Align(
        alignment: Alignment.centerRight,
        child: Text(libelle, style: TextStyle(color: couleur, fontSize: 13)),
      );
    }
    // Une action primaire unique, choisie par gravité (§12.3).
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
            child: const Text('Ignorer',
                style: TextStyle(color: Couleurs.tirageBrume)),
          ),
        FilledButton(
          key: Key('action-${c.id}'),
          style: FilledButton.styleFrom(
            backgroundColor: Couleurs.tirageFaisceau,
            foregroundColor: Couleurs.tirage,
            minimumSize: const Size(48, 44),
          ),
          onPressed: () => widget.surAction!(action),
          child: Text(libelle),
        ),
      ],
    );
  }
}
