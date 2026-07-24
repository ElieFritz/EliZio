import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/service_lizio.dart';
import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';
import '../urgence/protocole_urgence.dart';
import 'resultats.dart';

/// Le scan mis en scène (§4.2) : disque central, anneaux concentriques en
/// propagation (boucle 2,4 s), étiquettes apparaissant à mesure des réponses
/// RÉELLES des sources — jamais de fausse progression.
///
/// Règle absolue : si un résultat critique est présent, la séquence de
/// révélation est annulée et l'app bascule en Mode Urgence par un fondu simple.
class EcranScanEnCours extends StatefulWidget {
  const EcranScanEnCours({super.key});

  @override
  State<EcranScanEnCours> createState() => _EcranScanEnCoursEtat();
}

class _EcranScanEnCoursEtat extends State<EcranScanEnCours>
    with SingleTickerProviderStateMixin {
  late final AnimationController _anneaux;
  final List<String> _sources = [];

  @override
  void initState() {
    super.initState();
    _anneaux = AnimationController(
        vsync: this, duration: const Duration(milliseconds: 2400));
    WidgetsBinding.instance.addPostFrameCallback((_) {
      // prefers-reduced-motion (§5.5) : pas de boucle d'animation.
      if (!MediaQuery.of(context).disableAnimations) {
        _anneaux.repeat();
      }
      _lancer();
    });
  }

  Future<void> _lancer() async {
    final service = context.read<ServiceLizio>();
    final etat = context.read<EtatApp>();

    final resultat = await service.lancerScan(surSource: (source) {
      if (mounted) setState(() => _sources.add(source));
    });
    if (!mounted) return;

    if (resultat.critique) {
      // On ne met jamais en scène la découverte d'un drame : fondu direct.
      etat.recevoirResultats(resultat.correspondances); // bascule en urgence
      Navigator.of(context).pushReplacement(PageRouteBuilder(
        pageBuilder: (_, _, _) => const EcranProtocoleUrgence(),
        transitionsBuilder: (_, animation, _, enfant) =>
            FadeTransition(opacity: animation, child: enfant),
        transitionDuration: const Duration(milliseconds: 400),
      ));
      return;
    }

    etat.recevoirResultats(resultat.correspondances);
    Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => const EcranResultats()));
  }

  @override
  void dispose() {
    _anneaux.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            const Spacer(),
            SizedBox(
              width: 260,
              height: 260,
              child: AnimatedBuilder(
                animation: _anneaux,
                builder: (_, _) => CustomPaint(
                  painter: _PeintrePropagation(fraction: _anneaux.value),
                ),
              ),
            ),
            const SizedBox(height: 32),
            Text('Recherche en cours…',
                style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 16),
            // Étiquettes de sources : uniquement des réponses réelles.
            Wrap(
              spacing: 8,
              children: [
                for (final source in _sources)
                  Chip(
                    key: Key('source-$source'),
                    label: Text(source),
                    backgroundColor: Couleurs.indigoClair,
                    labelStyle: const TextStyle(color: Couleurs.indigo, fontSize: 13),
                  ),
              ],
            ),
            const Spacer(),
          ],
        ),
      ),
    );
  }
}

class _PeintrePropagation extends CustomPainter {
  _PeintrePropagation({required this.fraction});

  final double fraction;

  @override
  void paint(Canvas canvas, Size size) {
    final centre = size.center(Offset.zero);
    final rayonMax = size.width / 2;

    // Disque central : le visage capturé réduit en un disque (§4.2).
    canvas.drawCircle(centre, 36, Paint()..color = Couleurs.indigo);

    // Trois anneaux concentriques en propagation, déphasés d'un tiers.
    for (var i = 0; i < 3; i++) {
      final phase = (fraction + i / 3) % 1.0;
      final rayon = 36 + phase * (rayonMax - 36);
      final opacite = (1 - phase) * 0.5;
      canvas.drawCircle(
        centre,
        rayon,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..color = Couleurs.indigo.withValues(alpha: math.max(opacite, 0.02)),
      );
    }
  }

  @override
  bool shouldRepaint(_PeintrePropagation ancien) => ancien.fraction != fraction;
}
