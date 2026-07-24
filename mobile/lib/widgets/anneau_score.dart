import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../theme/couleurs.dart';

/// Anneau du score de vulnérabilité (0–100), objet central de l'accueil (§7.1).
class AnneauScore extends StatelessWidget {
  const AnneauScore({super.key, required this.valeur, required this.statut});

  final int valeur;
  final String statut;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: SizedBox(
        width: 180,
        height: 180,
        child: Stack(
          alignment: Alignment.center,
          children: [
            CustomPaint(
              size: const Size(180, 180),
              painter: _PeintreAnneau(fraction: valeur / 100),
            ),
            Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text('$valeur', style: Theme.of(context).textTheme.displaySmall),
                Text(statut, style: Theme.of(context).textTheme.bodySmall),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _PeintreAnneau extends CustomPainter {
  _PeintreAnneau({required this.fraction});
  final double fraction;

  @override
  void paint(Canvas canvas, Size size) {
    final centre = size.center(Offset.zero);
    final rayon = size.width / 2 - 8;
    final fond = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 10
      ..color = Couleurs.indigoClair;
    final avant = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 10
      ..strokeCap = StrokeCap.round
      ..color = Couleurs.indigo;
    canvas.drawCircle(centre, rayon, fond);
    canvas.drawArc(
      Rect.fromCircle(center: centre, radius: rayon),
      -math.pi / 2,
      2 * math.pi * fraction,
      false,
      avant,
    );
  }

  @override
  bool shouldRepaint(_PeintreAnneau ancien) => ancien.fraction != fraction;
}
