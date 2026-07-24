import 'package:flutter/material.dart';

/// Palette « chambre noire » (cahier des charges §5.2).
/// Le rouge est rationné : gravité critique uniquement.
abstract final class Couleurs {
  static const nuit = Color(0xFF0F1222);
  static const argent = Color(0xFFEEF0F3);
  static const papier = Color(0xFFFFFFFF);
  static const indigo = Color(0xFF4A43C4);
  static const indigoClair = Color(0xFFE8E7F9);
  static const safelight = Color(0xFFE2A03F);
  static const alerte = Color(0xFFC4443C);
  static const menthe = Color(0xFF2E9E7B);
  static const brume = Color(0xFF6B7185);

  /// Texte principal en Mode Urgence : contraste réduit sur fond nuit.
  static const texteUrgence = Color(0xFFC9CDD8);

  static Color parGravite(String gravite) => switch (gravite) {
        'critique' => alerte,
        'preoccupant' => safelight,
        'surveiller' => brume,
        _ => menthe,
      };
}
