import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../theme/couleurs.dart';
import '../theme/themes.dart';

/// Cadran de vulnérabilité (UI/UX §12.4) — le héros de l'accueil.
/// L'arc se remplit dans la couleur du niveau : surexposition → safelight →
/// fixateur. Chiffre central en Display, statut en micro capitales dessous.
class AnneauScore extends StatelessWidget {
  const AnneauScore({super.key, required this.valeur, required this.statut});

  final int valeur;
  final String statut;

  @override
  Widget build(BuildContext context) {
    final couleurArc = Couleurs.arcScore(valeur);
    return Center(
      child: SizedBox(
        width: 190,
        height: 190,
        child: Stack(
          alignment: Alignment.center,
          children: [
            CustomPaint(
              size: const Size(190, 190),
              painter: _PeintreCadran(fraction: valeur / 100, couleur: couleurArc),
            ),
            Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  '$valeur',
                  style: const TextStyle(
                    fontSize: 56,
                    height: 1.0,
                    fontWeight: FontWeight.w700,
                    letterSpacing: -1.5,
                    color: Couleurs.argent,
                    fontFeatures: [FontFeature.tabularFigures()],
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  statut.toUpperCase(),
                  style: styleMicro.copyWith(color: couleurArc),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _PeintreCadran extends CustomPainter {
  _PeintreCadran({required this.fraction, required this.couleur});

  final double fraction;
  final Color couleur;

  @override
  void paint(Canvas canvas, Size size) {
    final centre = size.center(Offset.zero);
    final rayon = size.width / 2 - 10;
    canvas.drawCircle(
      centre,
      rayon,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 10
        ..color = Couleurs.bacHaut,
    );
    canvas.drawArc(
      Rect.fromCircle(center: centre, radius: rayon),
      -math.pi / 2,
      2 * math.pi * fraction,
      false,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 10
        ..strokeCap = StrokeCap.round
        ..color = couleur,
    );
  }

  @override
  bool shouldRepaint(_PeintreCadran ancien) =>
      ancien.fraction != fraction || ancien.couleur != couleur;
}
