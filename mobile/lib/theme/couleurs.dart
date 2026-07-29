import 'package:flutter/material.dart';

/// Tokens « chambre noire » (cahier des charges UI/UX §4).
///
/// La sémantique est chimique : la couleur d'alerte ne s'appelle pas « rouge »
/// mais surexposition ; le vert de résolution s'appelle fixateur. Une seule
/// source de vérité, nommée comme dans le document de design.
abstract final class Couleurs {
  // ── Environnement et surfaces ──────────────────────────────────────────────
  /// Le fond, la pièce. Bleu-noir, jamais noir pur.
  static const chambre = Color(0xFF0B0E1A);

  /// Vignettage des bords, fond du Mode Urgence.
  static const chambreProfonde = Color(0xFF070912);

  /// Surface élevée sombre : cartes de chrome, feuilles, nav.
  static const bac = Color(0xFF14182A);

  /// Deuxième niveau d'élévation.
  static const bacHaut = Color(0xFF1C2138);

  /// Surface claire, réservée aux résultats photo et aux preuves.
  static const tirage = Color(0xFFFAF9F6);

  /// Bord et grain des tirages.
  static const tirageOmbre = Color(0xFFEDEAE3);

  // ── Accents chimiques ──────────────────────────────────────────────────────
  /// L'agrandisseur, la lumière d'analyse : action primaire, confiance.
  static const faisceau = Color(0xFF6B63F0);

  /// Fin du dégradé du faisceau — uniquement en dégradé (scan, héros).
  static const faisceauHalo = Color(0xFF9A6BF0);

  /// La lumière protectrice : jalons, progression, gravité « à surveiller ».
  static const safelight = Color(0xFFE8A13D);

  /// Safelight assombri : gravité « préoccupant ».
  static const safelightBraise = Color(0xFFC87A2E);

  /// Ce qui rend sûr : protégé, retiré, résolu.
  static const fixateur = Color(0xFF34C79A);

  /// La fuite, l'image ruinée. GRAVITÉ CRITIQUE UNIQUEMENT.
  static const surexposition = Color(0xFFF0564E);

  /// Halogénure d'argent : texte principal sur fond sombre.
  static const argent = Color(0xFFECEEF2);

  /// Texte secondaire sur fond sombre.
  static const brume = Color(0xFF8A90A6);

  /// Texte tertiaire, désactivé.
  static const brumeBasse = Color(0xFF565C72);

  // ── Sur surface « tirage » (claire) ────────────────────────────────────────
  static const tirageEncre = Color(0xFF12141F);
  static const tirageBrume = Color(0xFF5B6070);
  static const tirageFaisceau = Color(0xFF5249D6);

  // ── Le dégradé signature — un seul dans toute l'app (§4.4) ─────────────────
  /// Réservé à : anneau du scan, cadran actif, bouton pressé, halo du premier
  /// lancement. Jamais en fond de section, jamais en aplat de carte.
  static const degradeFaisceau = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [faisceau, faisceauHalo],
  );

  static Color parGravite(String gravite) => switch (gravite) {
        'critique' => surexposition,
        'preoccupant' => safelightBraise,
        'surveiller' => safelight,
        _ => brume,
      };

  /// Couleur de l'arc du cadran selon le score (§12.4) :
  /// surexposition → safelight → fixateur.
  static Color arcScore(int valeur) => switch (valeur) {
        < 40 => surexposition,
        < 70 => safelight,
        _ => fixateur,
      };
}
