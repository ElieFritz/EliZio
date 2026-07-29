import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import '../theme/couleurs.dart';

/// Courbe « développement » (UI/UX §10.1) : lente au départ, accélération vers
/// la netteté, arrêt net. Aucun rebond, jamais.
const courbeDeveloppement = Cubic(0.55, 0.0, 0.15, 1.0);

/// La Révélation (UI/UX §2.2) — la signature événementielle : le contenu
/// émerge comme un tirage dans le bain de révélateur. Du grain et de
/// l'obscurité vers la netteté, puis une onde de safelight traverse la
/// surface une fois. 720 ms, décalage de 80 ms entre éléments.
///
/// Réservée aux moments de vérité : résultats, score, dossier. Se dégrade en
/// fondu de 120 ms quand le système demande un mouvement réduit (§17).
///
/// Règle inviolable portée par les APPELANTS : jamais de Révélation sur un
/// résultat critique — fondu simple et bascule Urgence.
class Revelation extends StatefulWidget {
  const Revelation({super.key, this.index = 0, required this.child});

  final int index;
  final Widget child;

  @override
  State<Revelation> createState() => _RevelationEtat();
}

class _RevelationEtat extends State<Revelation>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controleur;
  late final CurvedAnimation _developpement;

  @override
  void initState() {
    super.initState();
    _controleur = AnimationController(
        vsync: this, duration: const Duration(milliseconds: 720));
    _developpement =
        CurvedAnimation(parent: _controleur, curve: courbeDeveloppement);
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
    _developpement.dispose();
    _controleur.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final mouvementReduit = MediaQuery.of(context).disableAnimations;
    return AnimatedBuilder(
      animation: _developpement,
      builder: (_, enfant) {
        final t = _developpement.value;
        if (mouvementReduit) {
          return Opacity(opacity: t, child: enfant);
        }
        // Émergence : opacité + scale 0.98→1 + montée de netteté (§10.1).
        Widget resultat = Opacity(
          opacity: 0.12 + 0.88 * t,
          child: Transform.scale(scale: 0.98 + 0.02 * t, child: enfant),
        );
        if (t < 1) {
          final sigma = (1 - t) * 3.5;
          resultat = ImageFiltered(
            imageFilter: ui.ImageFilter.blur(sigmaX: sigma, sigmaY: sigma),
            child: resultat,
          );
        }
        // L'onde de safelight : un bloom ambré traverse une fois, de gauche
        // à droite, dans le dernier tiers du développement.
        final onde = ((t - 0.55) / 0.45).clamp(0.0, 1.0);
        if (onde > 0 && onde < 1) {
          resultat = Stack(children: [
            resultat,
            Positioned.fill(
              child: IgnorePointer(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: Align(
                    alignment: Alignment(-1.6 + 3.2 * onde, 0),
                    child: FractionallySizedBox(
                      widthFactor: 0.45,
                      heightFactor: 1,
                      child: DecoratedBox(
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            colors: [
                              Couleurs.safelight.withValues(alpha: 0),
                              Couleurs.safelight.withValues(alpha: 0.14),
                              Couleurs.safelight.withValues(alpha: 0),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ),
                ),
              ),
            ),
          ]);
        }
        return resultat;
      },
      child: widget.child,
    );
  }
}
