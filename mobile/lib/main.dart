import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'api/service_lizio.dart';
import 'ecrans/onboarding/onboarding.dart';
import 'etat/etat_app.dart';
import 'theme/themes.dart';
import 'widgets/grain.dart';
import 'widgets/safelight.dart';

void main() => runApp(const ApplicationLizio());

/// liZio — ton visage t'appartient.
///
/// La chambre noire (cahier des charges UI/UX) : l'app vit dans le noir,
/// éclairée par deux lumières — le faisceau froid de l'agrandisseur et le
/// safelight ambré qui respire. Deux tempéraments : Veille (raffinement) et
/// Urgence (couloir, safelight éteint, aucun mouvement).
class ApplicationLizio extends StatelessWidget {
  const ApplicationLizio({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => EtatApp()),
        // modeDemo : données simulées tant que le backend n'est pas configuré.
        Provider(create: (_) => ServiceLizio(modeDemo: true)),
      ],
      child: Consumer<EtatApp>(
        builder: (context, etat, _) => MaterialApp(
          title: 'liZio',
          debugShowCheckedModeBanner: false,
          theme: etat.enUrgence ? themeUrgence : themeVeille,
          // La transition entre modes est un moment de design (§13.3) :
          // passage en Urgence 400 ms (le safelight s'éteint comme une
          // braise), retour en Veille 700 ms (on rouvre les yeux).
          themeAnimationDuration:
              Duration(milliseconds: etat.enUrgence ? 400 : 700),
          themeAnimationCurve: Curves.easeInOutCubic,
          builder: (context, enfant) => Stack(
            children: [
              ?enfant,
              // Le grain argentique : l'âme du produit, fixe, 2-3 % (§7).
              const Positioned.fill(child: Grain()),
              // Le safelight respire en Veille, s'éteint en Urgence (§2.1).
              Positioned.fill(
                child: AnimatedOpacity(
                  opacity: etat.enUrgence ? 0 : 1,
                  duration: Duration(milliseconds: etat.enUrgence ? 400 : 700),
                  curve: Curves.easeInOutCubic,
                  child: const Safelight(),
                ),
              ),
            ],
          ),
          home: const EcranOnboarding(),
        ),
      ),
    );
  }
}
