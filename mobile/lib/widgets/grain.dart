import 'dart:math' as math;
import 'dart:ui' show PointMode;

import 'package:flutter/material.dart';

/// Le grain argentique (UI/UX §7) : bruit très fin, fixe, jamais animé hors
/// Révélation. Décoratif — il se retire proprement (IgnorePointer, aucun
/// contenu sémantique). Rasterisé une fois via RepaintBoundary : coût nul en
/// continu, compatible Android d'entrée de gamme (§20.1).
class Grain extends StatelessWidget {
  const Grain({super.key, this.opacite = 0.03, this.sombre = false});

  final double opacite;

  /// Grain sombre pour les surfaces claires (tirages, 4 %).
  final bool sombre;

  @override
  Widget build(BuildContext context) {
    return IgnorePointer(
      child: RepaintBoundary(
        child: CustomPaint(
          size: Size.infinite,
          painter: _PeintreGrain(opacite: opacite, sombre: sombre),
        ),
      ),
    );
  }
}

class _PeintreGrain extends CustomPainter {
  _PeintreGrain({required this.opacite, required this.sombre});

  final double opacite;
  final bool sombre;

  @override
  void paint(Canvas canvas, Size size) {
    // Graine fixe : le grain est une texture, pas une animation.
    final aleatoire = math.Random(19);
    final couleur = (sombre ? Colors.black : Colors.white).withValues(alpha: opacite);
    final pinceau = Paint()
      ..color = couleur
      ..strokeWidth = 1.1
      ..strokeCap = StrokeCap.round;
    final nombre = (size.width * size.height / 340).clamp(200, 6000).toInt();
    final points = List.generate(
      nombre,
      (_) => Offset(
        aleatoire.nextDouble() * size.width,
        aleatoire.nextDouble() * size.height,
      ),
    );
    canvas.drawPoints(PointMode.points, points, pinceau);
  }

  @override
  bool shouldRepaint(_PeintreGrain ancien) =>
      ancien.opacite != opacite || ancien.sombre != sombre;
}
