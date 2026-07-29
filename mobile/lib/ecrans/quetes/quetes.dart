import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/service_lizio.dart';
import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';

/// Quêtes de protection (§7.2) : on gamifie la prévention, jamais la détection.
/// Progression en chemin (une quête débloque la suivante), pas de grille de
/// badges, pas de confettis, pas de comparaison sociale.
class EcranQuetes extends StatefulWidget {
  const EcranQuetes({super.key});

  @override
  State<EcranQuetes> createState() => _EcranQuetesEtat();
}

class _EcranQuetesEtat extends State<EcranQuetes> {
  List<Quete>? _quetes;

  static const _parcours = [
    ('fondations', 'Parcours Fondations'),
    ('vigilance', 'Parcours Vigilance'),
    ('bouclier', 'Parcours Bouclier'),
  ];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _charger());
  }

  Future<void> _charger() async {
    final quetes = await context.read<ServiceLizio>().obtenirQuetes();
    if (mounted) setState(() => _quetes = quetes);
  }

  Future<void> _completer(Quete quete) async {
    final service = context.read<ServiceLizio>();
    final etat = context.read<EtatApp>();
    final nouveauScore = await service.completerQuete(quete.code);
    etat.mettreAJourScoreValeur(nouveauScore);
    if (!mounted) return;
    // Sobre : pastille + score, pas de célébration plein écran (§6, interdits).
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Quête accomplie — score : $nouveauScore')),
    );
    await _charger();
  }

  @override
  Widget build(BuildContext context) {
    final quetes = _quetes;
    return Scaffold(
      appBar: AppBar(
          title: const Text('Quêtes de protection'),
          backgroundColor: Colors.transparent),
      body: quetes == null
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                for (final (code, titre) in _parcours) ...[
                  Text(titre, style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 8),
                  for (final quete in quetes.where((q) => q.parcours == code))
                    _tuile(quete),
                  const SizedBox(height: 24),
                ],
              ],
            ),
    );
  }

  Widget _tuile(Quete quete) {
    final (icone, couleur) = switch (quete.statut) {
      // Fixateur : la quête accomplie est « fixée » (UI/UX §1).
      'complete' => (Icons.check_circle, Couleurs.fixateur),
      'disponible' => (Icons.radio_button_unchecked, Couleurs.faisceau),
      _ => (Icons.lock_outline, Couleurs.brumeBasse),
    };
    return Card(
      child: ListTile(
        key: Key('quete-${quete.code}'),
        leading: Icon(icone, color: couleur),
        title: Text(
          quete.titre,
          style: TextStyle(
            fontSize: 15,
            color:
                quete.statut == 'verrouillee' ? Couleurs.brumeBasse : Couleurs.argent,
          ),
        ),
        enabled: quete.statut == 'disponible',
        onTap: quete.statut == 'disponible' ? () => _completer(quete) : null,
      ),
    );
  }
}
