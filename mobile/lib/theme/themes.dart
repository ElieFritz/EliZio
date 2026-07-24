import 'package:flutter/material.dart';

import 'couleurs.dart';

// TODO(design) : charger Bricolage Grotesque (display), Public Sans (corps) et
// JetBrains Mono (données techniques) en assets locaux — pas de google_fonts,
// l'app doit fonctionner hors ligne et en 3G (§5.5).

const _rayonCarte = 12.0;
const _rayonControle = 8.0;

TextTheme _texte(Color principal, Color secondaire) => TextTheme(
      displaySmall: TextStyle(
          fontSize: 32, fontWeight: FontWeight.w600, letterSpacing: -0.64, color: principal),
      headlineSmall: TextStyle(
          fontSize: 24, fontWeight: FontWeight.w600, letterSpacing: -0.48, color: principal),
      titleMedium: TextStyle(fontSize: 20, fontWeight: FontWeight.w600, color: principal),
      bodyLarge: TextStyle(fontSize: 17, height: 1.5, color: principal),
      bodyMedium: TextStyle(fontSize: 15, height: 1.5, color: principal),
      bodySmall: TextStyle(fontSize: 13, height: 1.5, color: secondaire),
    );

/// Mode Veille : fond clair argentique, animations complètes.
final ThemeData themeVeille = ThemeData(
  useMaterial3: true,
  scaffoldBackgroundColor: Couleurs.argent,
  colorScheme: ColorScheme.fromSeed(
    seedColor: Couleurs.indigo,
    primary: Couleurs.indigo,
    secondary: Couleurs.safelight,
    surface: Couleurs.papier,
    error: Couleurs.alerte,
  ),
  textTheme: _texte(Couleurs.nuit, Couleurs.brume),
  cardTheme: const CardThemeData(
    color: Couleurs.papier,
    elevation: 1,
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.all(Radius.circular(_rayonCarte))),
  ),
  filledButtonTheme: FilledButtonThemeData(
    style: FilledButton.styleFrom(
      backgroundColor: Couleurs.indigo,
      minimumSize: const Size(48, 48), // cibles tactiles 48 dp (§5.5)
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(_rayonControle)),
    ),
  ),
);

/// Mode Urgence : fond nuit, contraste réduit, AUCUN mouvement (fondus 120 ms),
/// aucune couleur vive, gamification masquée par les écrans eux-mêmes.
final ThemeData themeUrgence = ThemeData(
  useMaterial3: true,
  scaffoldBackgroundColor: Couleurs.nuit,
  colorScheme: ColorScheme.fromSeed(
    seedColor: Couleurs.indigo,
    brightness: Brightness.dark,
    primary: Couleurs.indigoClair,
    surface: const Color(0xFF181C30),
    error: Couleurs.alerte,
  ),
  textTheme: _texte(Couleurs.texteUrgence, Couleurs.brume),
  cardTheme: const CardThemeData(
    color: Color(0xFF181C30),
    elevation: 0,
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.all(Radius.circular(_rayonCarte))),
  ),
  filledButtonTheme: FilledButtonThemeData(
    style: FilledButton.styleFrom(
      backgroundColor: Couleurs.indigoClair,
      foregroundColor: Couleurs.nuit,
      minimumSize: const Size(48, 48),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(_rayonControle)),
    ),
  ),
  // Aucun mouvement : les transitions d'écran deviennent des fondus.
  pageTransitionsTheme: const PageTransitionsTheme(builders: {
    TargetPlatform.android: FadeUpwardsPageTransitionsBuilder(),
    TargetPlatform.iOS: FadeUpwardsPageTransitionsBuilder(),
  }),
);
