import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/service_lizio.dart';
import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';
import '../../widgets/carte_resultat.dart';
import '../accueil.dart';

/// La révélation (§4.2) : les cartes se développent comme un tirage
/// photographique — d'un état sombre et granuleux vers la netteté.
/// Décalage de 80 ms entre les cartes, 900 ms au total, easeOutCubic.
/// C'est le seul endroit de l'application avec ce niveau d'animation.
class EcranResultats extends StatelessWidget {
  const EcranResultats({super.key});

  @override
  Widget build(BuildContext context) {
    // Source de vérité : l'état — les actions (signaler, ignorer…) se
    // reflètent immédiatement sur les cartes.
    final correspondances = context.watch<EtatApp>().correspondances;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Résultats'),
        backgroundColor: Colors.transparent,
        automaticallyImplyLeading: false,
      ),
      body: correspondances.isEmpty
          ? Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.check_circle_outline,
                        size: 64, color: Couleurs.menthe),
                    const SizedBox(height: 16),
                    Text('Rien à signaler.',
                        style: Theme.of(context).textTheme.headlineSmall),
                    const SizedBox(height: 8),
                    Text(
                      'Aucune correspondance trouvée sur les sources interrogées.',
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
            )
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Text(
                  '${correspondances.length} correspondance(s)',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
                const SizedBox(height: 8),
                for (final (index, correspondance) in correspondances.indexed)
                  _Revelation(
                    index: index,
                    child: CarteResultat(
                      correspondance: correspondance,
                      surAction: (action) =>
                          _agir(context, correspondance, action),
                    ),
                  ),
              ],
            ),
      bottomNavigationBar: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: FilledButton(
            key: const Key('vers-accueil'),
            style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(56)),
            onPressed: () => Navigator.of(context).pushAndRemoveUntil(
              MaterialPageRoute(builder: (_) => const EcranAccueil()),
              (_) => false,
            ),
            child: const Text('Voir mon tableau de bord'),
          ),
        ),
      ),
    );
  }

  Future<void> _agir(
      BuildContext context, Correspondance correspondance, String action) async {
    final service = context.read<ServiceLizio>();
    final etat = context.read<EtatApp>();

    if (action == 'signaler') {
      final plateforme = await showModalBottomSheet<String>(
        context: context,
        builder: (_) => const _ChoixPlateforme(),
      );
      if (plateforme == null || !context.mounted) return;
      final texte = await service.signaler(correspondance.id, plateforme);
      etat.majStatutCorrespondance(correspondance.id, 'signale');
      if (!context.mounted) return;
      await showDialog<void>(
        context: context,
        builder: (contexteDialogue) => AlertDialog(
          title: const Text('Signalement envoyé'),
          content: Text(texte),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(contexteDialogue).pop(),
              child: const Text('Fermer'),
            ),
          ],
        ),
      );
      return;
    }

    await service.changerStatut(correspondance.id, action);
    etat.majStatutCorrespondance(correspondance.id, action);
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
      content: Text(action == 'surveille'
          ? 'Correspondance placée sous surveillance.'
          : 'Correspondance ignorée.'),
    ));
  }
}

class _ChoixPlateforme extends StatelessWidget {
  const _ChoixPlateforme();

  static const _plateformes = [
    ('meta', 'Facebook / Instagram'),
    ('tiktok', 'TikTok'),
    ('google', 'Google (désindexation)'),
    ('hebergeur', 'Hébergeur du site'),
  ];

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Padding(
            padding: EdgeInsets.all(16),
            child: Text('Signaler à…'),
          ),
          for (final (code, nom) in _plateformes)
            ListTile(
              key: Key('plateforme-$code'),
              title: Text(nom),
              onTap: () => Navigator.of(context).pop(code),
            ),
        ],
      ),
    );
  }
}

/// Développement photographique : fondu depuis un état sombre + flou vers la
/// netteté. Se dégrade en fondu de 120 ms si les animations sont réduites.
class _Revelation extends StatefulWidget {
  const _Revelation({required this.index, required this.child});

  final int index;
  final Widget child;

  @override
  State<_Revelation> createState() => _RevelationEtat();
}

class _RevelationEtat extends State<_Revelation>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controleur;
  late final CurvedAnimation _courbe;

  @override
  void initState() {
    super.initState();
    _controleur = AnimationController(
        vsync: this, duration: const Duration(milliseconds: 480));
    _courbe = CurvedAnimation(parent: _controleur, curve: Curves.easeOutCubic);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      if (MediaQuery.of(context).disableAnimations) {
        _controleur.duration = const Duration(milliseconds: 120);
        _controleur.forward();
        return;
      }
      Future<void>.delayed(Duration(milliseconds: 80 * widget.index), () {
        if (mounted) _controleur.forward();
      });
    });
  }

  @override
  void dispose() {
    _courbe.dispose();
    _controleur.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final mouvementReduit = MediaQuery.of(context).disableAnimations;
    return AnimatedBuilder(
      animation: _courbe,
      builder: (_, enfant) {
        final t = _courbe.value;
        Widget resultat = Opacity(opacity: 0.15 + 0.85 * t, child: enfant);
        if (!mouvementReduit && t < 1) {
          final sigma = (1 - t) * 4;
          resultat = ImageFiltered(
            imageFilter: ui.ImageFilter.blur(sigmaX: sigma, sigmaY: sigma),
            child: resultat,
          );
        }
        return resultat;
      },
      child: widget.child,
    );
  }
}
