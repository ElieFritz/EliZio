import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'api/service_lizio.dart';
import 'ecrans/onboarding/onboarding.dart';
import 'etat/etat_app.dart';
import 'theme/themes.dart';

void main() => runApp(const ApplicationLizio());

/// liZio — ton visage t'appartient.
///
/// Une même application, deux états émotionnels : le thème bascule entre
/// Mode Veille (clair, animé, gamifié) et Mode Urgence (nuit, sans mouvement,
/// sans gamification, sans paywall) — cahier des charges §2.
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
          // Bascule Urgence : fondu de 400 ms, arrêt de toute autre animation.
          themeAnimationDuration: const Duration(milliseconds: 400),
          home: const EcranPromesse(),
        ),
      ),
    );
  }
}
