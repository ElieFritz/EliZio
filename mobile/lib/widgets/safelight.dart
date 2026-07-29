import 'package:flutter/material.dart';

import '../theme/couleurs.dart';

/// Le safelight (UI/UX §2.1) — la signature ambiante : une lueur ambrée qui
/// respire lentement dans un coin de l'écran. Cycle 6 s, opacité 0.04↔0.08,
/// easeInOutSine. Elle dit sans un mot : tu es dans un endroit protégé.
///
/// - `prefers-reduced-motion` : la respiration cesse, lueur fixe à 0.05.
/// - En Mode Urgence, le parent l'éteint (AnimatedOpacity vers 0).
/// - Simple dégradé radial : aucun calcul lourd en boucle (§20.1).
class Safelight extends StatefulWidget {
  const Safelight({super.key});

  @override
  State<Safelight> createState() => _SafelightEtat();
}

class _SafelightEtat extends State<Safelight>
    with SingleTickerProviderStateMixin {
  late final AnimationController _respiration;

  @override
  void initState() {
    super.initState();
    _respiration =
        AnimationController(vsync: this, duration: const Duration(seconds: 6));
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && !MediaQuery.of(context).disableAnimations) {
        _respiration.repeat(reverse: true);
      }
    });
  }

  @override
  void dispose() {
    _respiration.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final mouvementReduit = MediaQuery.of(context).disableAnimations;
    return IgnorePointer(
      child: AnimatedBuilder(
        animation: _respiration,
        builder: (_, _) {
          final t = Curves.easeInOutSine.transform(_respiration.value);
          final alpha = mouvementReduit ? 0.05 : 0.04 + 0.04 * t;
          return DecoratedBox(
            decoration: BoxDecoration(
              gradient: RadialGradient(
                center: const Alignment(1.1, -1.1), // coin supérieur droit
                radius: 1.4,
                colors: [
                  Couleurs.safelight.withValues(alpha: alpha),
                  Couleurs.safelight.withValues(alpha: 0),
                ],
              ),
            ),
            child: const SizedBox.expand(),
          );
        },
      ),
    );
  }
}
