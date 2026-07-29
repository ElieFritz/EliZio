import 'package:flutter/material.dart';

import 'couleurs.dart';

// TODO(design) : embarquer Bricolage Grotesque (display), Public Sans (corps)
// et JetBrains Mono (données) en assets locaux — l'app doit fonctionner hors
// ligne et en 3G (UI/UX §17). En attendant, l'échelle §5.2 est appliquée aux
// polices système.

const _rayonCarte = 12.0;
const _rayonBouton = 14.0;

/// Style « donnée vérifiable » : tout ce qui est technique est en mono (§5.1).
const styleMono = TextStyle(
  fontFamily: 'monospace',
  fontSize: 13,
  letterSpacing: 0.4,
);

/// Micro en capitales espacées, façon planche-contact annotée (§5.2).
const styleMicro = TextStyle(
  fontSize: 11,
  height: 1.35,
  fontWeight: FontWeight.w500,
  letterSpacing: 0.44,
);

TextTheme _texte(Color principal, Color secondaire) => TextTheme(
      displayLarge: TextStyle(
          fontSize: 40, height: 1.05, fontWeight: FontWeight.w600,
          letterSpacing: -1.2, color: principal),
      displaySmall: TextStyle(
          fontSize: 32, height: 1.10, fontWeight: FontWeight.w600,
          letterSpacing: -0.64, color: principal),
      headlineSmall: TextStyle(
          fontSize: 24, height: 1.15, fontWeight: FontWeight.w600,
          letterSpacing: -0.24, color: principal),
      titleMedium: TextStyle(
          fontSize: 20, height: 1.25, fontWeight: FontWeight.w600, color: principal),
      titleSmall: TextStyle(
          fontSize: 17, height: 1.35, fontWeight: FontWeight.w500, color: principal),
      bodyLarge: TextStyle(fontSize: 17, height: 1.35, color: principal),
      bodyMedium: TextStyle(fontSize: 15, height: 1.55, color: principal),
      bodySmall: TextStyle(fontSize: 13, height: 1.45, color: secondaire),
      labelSmall: styleMicro.copyWith(color: secondaire),
    );

ThemeData _base({
  required Color fond,
  required TextTheme texte,
  required Color primaire,
}) =>
    ThemeData(
      useMaterial3: true,
      scaffoldBackgroundColor: fond,
      colorScheme: ColorScheme.dark(
        primary: primaire,
        secondary: Couleurs.safelight,
        surface: Couleurs.bac,
        onSurface: Couleurs.argent,
        error: Couleurs.surexposition,
      ),
      textTheme: texte,
      appBarTheme: const AppBarTheme(
        backgroundColor: Colors.transparent,
        foregroundColor: Couleurs.argent,
        elevation: 0,
      ),
      cardTheme: const CardThemeData(
        color: Couleurs.bac,
        elevation: 0,
        margin: EdgeInsets.symmetric(vertical: 6),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.all(Radius.circular(_rayonCarte)),
          // Liseré interne haut : la lumière qui touche la surface (§7).
          side: BorderSide(color: Color(0x0DFFFFFF)),
        ),
      ),
      // Bouton « Le Faisceau » (§12.1) : rayon 14, hauteur 54, ancré bas.
      filledButtonTheme: FilledButtonThemeData(
        style: ButtonStyle(
          backgroundColor: WidgetStateProperty.resolveWith(
            (etats) => etats.contains(WidgetState.disabled)
                ? Couleurs.bacHaut
                : Couleurs.faisceau,
          ),
          foregroundColor: WidgetStateProperty.resolveWith(
            (etats) => etats.contains(WidgetState.disabled)
                ? Couleurs.brumeBasse
                : Couleurs.argent,
          ),
          minimumSize: const WidgetStatePropertyAll(Size(48, 54)),
          shape: WidgetStatePropertyAll(RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(_rayonBouton))),
          textStyle: const WidgetStatePropertyAll(
              TextStyle(fontSize: 17, fontWeight: FontWeight.w600)),
        ),
      ),
      // Bouton secondaire (§12.2) : contour brume-basse, texte argent.
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: Couleurs.argent,
          side: const BorderSide(color: Couleurs.brumeBasse, width: 1.5),
          minimumSize: const Size(48, 48),
          shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(_rayonBouton)),
        ),
      ),
      // Champ de saisie (§12.7) : fond bac, bordure basse, erreur factuelle.
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: Couleurs.bac,
        border: const UnderlineInputBorder(
            borderSide: BorderSide(color: Couleurs.brumeBasse, width: 1.5)),
        enabledBorder: const UnderlineInputBorder(
            borderSide: BorderSide(color: Couleurs.brumeBasse, width: 1.5)),
        focusedBorder: const UnderlineInputBorder(
            borderSide: BorderSide(color: Couleurs.faisceau, width: 1.5)),
        errorBorder: const UnderlineInputBorder(
            borderSide: BorderSide(color: Couleurs.surexposition, width: 1.5)),
        hintStyle: const TextStyle(color: Couleurs.brumeBasse),
        labelStyle: const TextStyle(color: Couleurs.brume),
      ),
      // Feuille modale (§12.6) : bac, coins supérieurs 20.
      bottomSheetTheme: const BottomSheetThemeData(
        backgroundColor: Couleurs.bac,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
        ),
      ),
      snackBarTheme: const SnackBarThemeData(
        backgroundColor: Couleurs.bacHaut,
        contentTextStyle: TextStyle(color: Couleurs.argent, fontSize: 15),
      ),
      dialogTheme: const DialogThemeData(
        backgroundColor: Couleurs.bac,
        titleTextStyle: TextStyle(
            color: Couleurs.argent, fontSize: 20, fontWeight: FontWeight.w600),
        contentTextStyle:
            TextStyle(color: Couleurs.brume, fontSize: 15, height: 1.55),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(foregroundColor: Couleurs.faisceau),
      ),
      listTileTheme: const ListTileThemeData(
        textColor: Couleurs.argent,
        iconColor: Couleurs.brume,
      ),
      progressIndicatorTheme: const ProgressIndicatorThemeData(
        color: Couleurs.faisceau,
        linearTrackColor: Couleurs.bacHaut,
      ),
      checkboxTheme: CheckboxThemeData(
        fillColor: WidgetStateProperty.resolveWith(
          (etats) => etats.contains(WidgetState.selected)
              ? Couleurs.faisceau
              : Colors.transparent,
        ),
        side: const BorderSide(color: Couleurs.brume, width: 1.5),
      ),
    );

/// Mode Veille : la chambre. Safelight qui respire, système de mouvement
/// complet, tirages clairs qui flottent dans le noir (§13.1).
final ThemeData themeVeille = _base(
  fond: Couleurs.chambre,
  primaire: Couleurs.faisceau,
  texte: _texte(Couleurs.argent, Couleurs.brume),
);

/// Mode Urgence : la chambre profonde. Safelight éteint, AUCUN mouvement
/// (fondus 120 ms), typographie plus grande et aérée, contraste AAA (§13.2).
final ThemeData themeUrgence = _base(
  fond: Couleurs.chambreProfonde,
  primaire: Couleurs.argent,
  texte: _texte(Couleurs.argent, Couleurs.brume).copyWith(
    bodyLarge: const TextStyle(fontSize: 19, height: 1.6, color: Couleurs.argent),
  ),
).copyWith(
  // Aucun mouvement : les transitions d'écran deviennent des fondus.
  pageTransitionsTheme: const PageTransitionsTheme(builders: {
    TargetPlatform.android: FadeUpwardsPageTransitionsBuilder(),
    TargetPlatform.iOS: FadeUpwardsPageTransitionsBuilder(),
  }),
);
