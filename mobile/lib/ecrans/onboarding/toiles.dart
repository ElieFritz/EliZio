import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../theme/couleurs.dart';

/// Les toiles d'onboarding : trois scènes de chambre noire peintes en code.
///
/// Le cahier UI/UX (§9) proscrit les photos stock et les personnages plats ;
/// les illustrations sont des « tirages » — monochromes teintés safelight,
/// grain marqué, un seul point de couleur faisceau. Peindre les fonds plutôt
/// qu'embarquer des images : zéro asset, zéro réseau, léger sur un Android
/// d'entrée de gamme (§20.1). Statiques — aucune boucle d'animation.

/// Toile 1 — Le faisceau de l'agrandisseur : un cône de lumière froide tombe
/// sur un tirage en cours de projection, poussières en suspension.
class ToileFaisceau extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final l = size.width;
    final h = size.height;
    final source = Offset(l * 0.68, -h * 0.04);

    // Le cône extérieur, puis un cône intérieur plus vif : la lumière a de
    // l'épaisseur, comme dans la vraie pièce.
    for (final (ouverture, alpha) in [(0.42, 0.10), (0.24, 0.14)]) {
      final cone = Path()
        ..moveTo(source.dx, source.dy)
        ..lineTo(l * (0.68 - ouverture), h * 0.86)
        ..lineTo(l * (0.68 + ouverture * 0.8), h * 0.86)
        ..close();
      canvas.drawPath(
        cone,
        Paint()
          ..shader = LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [
              Couleurs.faisceauHalo.withValues(alpha: alpha),
              Couleurs.faisceau.withValues(alpha: alpha * 0.45),
              Couleurs.faisceau.withValues(alpha: 0),
            ],
          ).createShader(Offset.zero & size),
      );
    }

    // Poussières en suspension dans le faisceau.
    final aleatoire = math.Random(31);
    for (var i = 0; i < 70; i++) {
      final t = aleatoire.nextDouble();
      final largeurCone = 0.05 + t * 0.36;
      final dx = l * (0.68 + (aleatoire.nextDouble() * 2 - 1.05) * largeurCone);
      final dy = h * (0.02 + t * 0.78);
      canvas.drawCircle(
        Offset(dx, dy),
        0.5 + aleatoire.nextDouble() * 0.9,
        Paint()
          ..color = Couleurs.argent
              .withValues(alpha: 0.04 + aleatoire.nextDouble() * 0.10),
      );
    }

    // Le tirage projeté, posé sous le faisceau, légèrement incliné.
    _tirage(
      canvas,
      centre: Offset(l * 0.55, h * 0.62),
      taille: Size(l * 0.34, l * 0.42),
      rotation: -0.06,
      alpha: 0.95,
      pointFaisceau: true,
    );
  }

  @override
  bool shouldRepaint(ToileFaisceau ancien) => false;
}

/// Toile 2 — La recherche : le champ d'anneaux concentriques du scan, des
/// points lumineux (les correspondances), un négatif qui traverse la scène.
class ToileRecherche extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final l = size.width;
    final h = size.height;
    final centre = Offset(l * 0.5, h * 0.36);

    // Les anneaux, de plus en plus discrets vers l'extérieur.
    for (var i = 0; i < 7; i++) {
      final rayon = l * 0.10 + i * l * 0.115;
      canvas.drawCircle(
        centre,
        rayon,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1
          ..color = Couleurs.faisceau.withValues(alpha: 0.26 - i * 0.033),
      );
    }
    // Le disque central : le visage devenu lumière.
    canvas.drawCircle(
      centre,
      l * 0.055,
      Paint()
        ..shader = Couleurs.degradeFaisceau
            .createShader(Rect.fromCircle(center: centre, radius: l * 0.055)),
    );

    // Les correspondances : quelques points sur les anneaux. La chaleur du
    // safelight pour celles qui comptent, la brume pour le reste.
    final aleatoire = math.Random(11);
    for (var i = 0; i < 14; i++) {
      final angle = aleatoire.nextDouble() * 2 * math.pi;
      final rayon = l * (0.12 + aleatoire.nextInt(6) * 0.115);
      final position =
          centre + Offset(math.cos(angle) * rayon, math.sin(angle) * rayon);
      final chaude = i % 5 == 0;
      if (chaude) {
        canvas.drawCircle(position, 8,
            Paint()..color = Couleurs.safelight.withValues(alpha: 0.16));
      }
      canvas.drawCircle(
        position,
        chaude ? 3.0 : 2.0,
        Paint()
          ..color = chaude
              ? Couleurs.safelight.withValues(alpha: 0.9)
              : Couleurs.brume.withValues(alpha: 0.5),
      );
    }

    // Le négatif : une bande de film traverse le bas de la scène.
    canvas.save();
    canvas.translate(0, h * 0.78);
    canvas.rotate(-0.10);
    final encreFilm = Paint()
      ..style = PaintingStyle.stroke
      ..color = Couleurs.argent.withValues(alpha: 0.10);
    final perforation = Paint()..color = Couleurs.argent.withValues(alpha: 0.08);
    for (var x = -l * 0.1; x < l * 1.2; x += l * 0.16) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(
            Rect.fromLTWH(x, 0, l * 0.13, l * 0.10), const Radius.circular(2)),
        encreFilm,
      );
      for (var p = 0; p < 4; p++) {
        final px = x + l * 0.013 + p * l * 0.036;
        canvas.drawCircle(Offset(px, -l * 0.022), 1.6, perforation);
        canvas.drawCircle(Offset(px, l * 0.122), 1.6, perforation);
      }
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(ToileRecherche ancien) => false;
}

/// Toile 3 — Le safelight : la lueur ambrée protectrice, trois tirages qui
/// sèchent sur un fil. Celui du centre est fixé — le point fixateur.
class ToileSafelight extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final l = size.width;
    final h = size.height;

    // La lueur ambrée, plus présente qu'ailleurs : c'est son écran.
    canvas.drawRect(
      Offset.zero & size,
      Paint()
        ..shader = RadialGradient(
          center: const Alignment(-0.4, -0.75),
          radius: 1.25,
          colors: [
            Couleurs.safelight.withValues(alpha: 0.20),
            Couleurs.safelightBraise.withValues(alpha: 0.06),
            Couleurs.safelight.withValues(alpha: 0),
          ],
        ).createShader(Offset.zero & size),
    );

    // Le fil, légèrement détendu.
    final fil = Path()
      ..moveTo(-l * 0.05, h * 0.30)
      ..quadraticBezierTo(l * 0.5, h * 0.36, l * 1.05, h * 0.28);
    canvas.drawPath(
      fil,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2
        ..color = Couleurs.brumeBasse.withValues(alpha: 0.6),
    );

    // Trois tirages suspendus ; le central est net et fixé.
    for (final (t, rotation, alpha, fixe) in [
      (0.22, 0.05, 0.78, false),
      (0.50, -0.03, 0.96, true),
      (0.78, 0.06, 0.78, false),
    ]) {
      final sommet = _pointSurFil(l, h, t);
      // La pince.
      canvas.drawRect(
        Rect.fromCenter(center: sommet + const Offset(0, 5), width: 5, height: 12),
        Paint()..color = Couleurs.brumeBasse.withValues(alpha: 0.8),
      );
      _tirage(
        canvas,
        centre: sommet + Offset(0, 12 + l * 0.145),
        taille: Size(l * 0.24, l * 0.29),
        rotation: rotation,
        alpha: alpha,
        pointFixateur: fixe,
      );
    }
  }

  Offset _pointSurFil(double l, double h, double t) {
    // Point sur la courbe quadratique du fil.
    final p0 = Offset(-l * 0.05, h * 0.30);
    final p1 = Offset(l * 0.5, h * 0.36);
    final p2 = Offset(l * 1.05, h * 0.28);
    final u = 1 - t;
    return p0 * (u * u) + p1 * (2 * u * t) + p2 * (t * t);
  }

  @override
  bool shouldRepaint(ToileSafelight ancien) => false;
}

/// Un tirage abstrait : surface claire, grain, contenu monochrome suggéré —
/// jamais un visage identifiable. Un seul point de couleur (§9).
void _tirage(
  Canvas canvas, {
  required Offset centre,
  required Size taille,
  double rotation = 0,
  double alpha = 0.95,
  bool pointFaisceau = false,
  bool pointFixateur = false,
}) {
  canvas.save();
  canvas.translate(centre.dx, centre.dy);
  canvas.rotate(rotation);
  final cadre = Rect.fromCenter(
      center: Offset.zero, width: taille.width, height: taille.height);

  canvas.drawRRect(
    RRect.fromRectAndRadius(cadre.shift(const Offset(0, 6)), const Radius.circular(6)),
    Paint()
      ..color = Colors.black.withValues(alpha: 0.35)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 14),
  );
  canvas.drawRRect(
    RRect.fromRectAndRadius(cadre, const Radius.circular(6)),
    Paint()..color = Couleurs.tirage.withValues(alpha: alpha),
  );
  canvas.drawRRect(
    RRect.fromRectAndRadius(cadre.deflate(5), const Radius.circular(3)),
    Paint()
      ..style = PaintingStyle.stroke
      ..color = Couleurs.tirageOmbre.withValues(alpha: alpha),
  );

  // Contenu suggéré : un horizon et un disque, teintés safelight.
  final encre = Paint()
    ..color = Couleurs.safelightBraise.withValues(alpha: 0.30 * alpha);
  canvas.drawCircle(
      Offset(-taille.width * 0.12, -taille.height * 0.12), taille.width * 0.14, encre);
  canvas.drawRect(
    Rect.fromLTWH(-taille.width * 0.38, taille.height * 0.10, taille.width * 0.76,
        taille.height * 0.045),
    encre,
  );

  // Grain du tirage.
  final aleatoire = math.Random(centre.dx.toInt());
  final grain = Paint()..color = Colors.black.withValues(alpha: 0.05);
  for (var i = 0; i < 40; i++) {
    canvas.drawCircle(
      Offset(
        (aleatoire.nextDouble() - 0.5) * taille.width * 0.9,
        (aleatoire.nextDouble() - 0.5) * taille.height * 0.9,
      ),
      0.6,
      grain,
    );
  }

  if (pointFaisceau) {
    canvas.drawCircle(
      Offset(taille.width * 0.30, taille.height * 0.34),
      4,
      Paint()..color = Couleurs.faisceau,
    );
  }
  if (pointFixateur) {
    canvas.drawCircle(
      Offset(taille.width * 0.30, taille.height * 0.34),
      4,
      Paint()..color = Couleurs.fixateur,
    );
  }
  canvas.restore();
}
