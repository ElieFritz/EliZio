import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/service_lizio.dart';
import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';
import '../../theme/themes.dart';
import '../../widgets/carte_resultat.dart';
import '../../widgets/revelation.dart';
import '../accueil.dart';

/// Résultats — la planche-contact (UI/UX §14.4) : les cartes Tirage arrivent
/// en Révélation échelonnée, comme des tirages qui sèchent sur un fil.
/// En haut, un résumé sobre. Aucune dramatisation.
class EcranResultats extends StatelessWidget {
  const EcranResultats({super.key, this.statutScan = 'termine'});

  /// Une panne de source n'est jamais présentée comme une bonne nouvelle.
  final String statutScan;

  @override
  Widget build(BuildContext context) {
    // Source de vérité : l'état — les actions se reflètent immédiatement.
    final correspondances = context.watch<EtatApp>().correspondances;
    final texte = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Planche-contact'),
        automaticallyImplyLeading: false,
      ),
      body: statutScan == 'echec' ||
              (statutScan == 'partiel' && correspondances.isEmpty)
          ? _RechercheIncomplete(echec: statutScan == 'echec')
          : correspondances.isEmpty
          ? Center(
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    // Un état vide est une bonne nouvelle (§16).
                    const Icon(Icons.check_circle_outline,
                        size: 64, color: Couleurs.fixateur),
                    const SizedBox(height: 16),
                    Text('Rien ne circule.', style: texte.headlineSmall),
                    const SizedBox(height: 8),
                    Text(
                      'Ton image est sous contrôle. Active la veille pour '
                      'que ça le reste.',
                      textAlign: TextAlign.center,
                      style: texte.bodySmall,
                    ),
                  ],
                ),
              ),
            )
          : ListView(
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
              children: [
                Text(_resume(correspondances),
                    style: texte.titleSmall?.copyWith(color: Couleurs.brume)),
                if (statutScan == 'partiel')
                  Text('Une source n\'a pas répondu : la liste peut être incomplète.',
                      style: texte.bodySmall),
                const SizedBox(height: 8),
                for (final (index, correspondance) in correspondances.indexed)
                  Revelation(
                    index: index,
                    child: CarteResultat(
                      correspondance: correspondance,
                      numero: index + 1,
                      surAction: (action) =>
                          _agir(context, correspondance, action),
                    ),
                  ),
              ],
            ),
      bottomNavigationBar: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: FilledButton(
            key: const Key('vers-accueil'),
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

  /// Résumé sobre : « 3 correspondances · 1 à surveiller » (§14.4).
  String _resume(List<Correspondance> correspondances) {
    final n = correspondances.length;
    final aExaminer = correspondances
        .where((c) =>
            c.statut == 'nouveau' &&
            (c.gravite == 'surveiller' || c.gravite == 'preoccupant'))
        .length;
    final base = '$n correspondance${n > 1 ? 's' : ''}';
    return aExaminer > 0 ? '$base · $aExaminer à surveiller' : base;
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
          content: Text(texte, style: styleMono.copyWith(height: 1.6)),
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

class _RechercheIncomplete extends StatelessWidget {
  const _RechercheIncomplete({required this.echec});

  final bool echec;

  @override
  Widget build(BuildContext context) {
    final texte = Theme.of(context).textTheme;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.cloud_off_outlined,
                size: 64, color: Couleurs.brume),
            const SizedBox(height: 16),
            Text(
              echec ? 'La recherche n\'a pas abouti.' : 'Recherche incomplète.',
              style: texte.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text(
              echec
                  ? 'Aucune source n\'a répondu. Ce scan n\'est pas décompté : '
                      'tu peux réessayer plus tard.'
                  : 'Rien trouvé dans les sources qui ont répondu, mais une '
                      'source était indisponible.',
              textAlign: TextAlign.center,
              style: texte.bodySmall,
            ),
          ],
        ),
      ),
    );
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
          Container(
            width: 36,
            height: 4,
            margin: const EdgeInsets.only(top: 12),
            decoration: BoxDecoration(
              color: Couleurs.brumeBasse,
              borderRadius: BorderRadius.circular(999),
            ),
          ),
          const Padding(
            padding: EdgeInsets.all(16),
            child: Text('Signaler à…',
                style: TextStyle(color: Couleurs.argent, fontSize: 17)),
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
