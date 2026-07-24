import 'package:flutter/foundation.dart';

enum ModeApp { veille, urgence }

class Correspondance {
  const Correspondance({
    required this.id,
    required this.urlSource,
    required this.domaine,
    required this.gravite,
    required this.justification,
    this.statut = 'nouveau',
  });

  final String id;
  final String urlSource;
  final String domaine;
  final String gravite;
  final String justification;
  final String statut;

  factory Correspondance.depuisJson(Map<String, dynamic> json) => Correspondance(
        id: json['id'] as String,
        urlSource: json['url_source'] as String,
        domaine: json['domaine'] as String,
        gravite: json['gravite'] as String,
        justification: (json['justification'] as String?) ?? '',
        statut: (json['statut'] as String?) ?? 'nouveau',
      );

  Correspondance copierAvecStatut(String nouveauStatut) => Correspondance(
        id: id,
        urlSource: urlSource,
        domaine: domaine,
        gravite: gravite,
        justification: justification,
        statut: nouveauStatut,
      );
}

/// État global : mode (veille/urgence), score, correspondances.
///
/// Règles portées par cet état (cahier des charges §2) :
/// - la bascule en urgence est immédiate et supprime toute gamification ;
/// - « Je vais mieux » restaure le Mode Veille.
class EtatApp extends ChangeNotifier {
  ModeApp _mode = ModeApp.veille;
  int score = 45;
  String statutScore = 'Couvert';
  List<String> actions = const [
    'Passer vos profils sociaux en privé (+25 points)',
    'Activer la double authentification (+20 points)',
  ];
  List<Correspondance> correspondances = const [];

  ModeApp get mode => _mode;
  bool get enUrgence => _mode == ModeApp.urgence;

  void basculerEnUrgence() {
    _mode = ModeApp.urgence;
    notifyListeners();
  }

  /// Bouton « Je vais mieux ».
  void revenirEnVeille() {
    _mode = ModeApp.veille;
    notifyListeners();
  }

  void mettreAJourScore(int valeur, String statut, List<String> nouvellesActions) {
    score = valeur;
    statutScore = statut;
    actions = nouvellesActions;
    notifyListeners();
  }

  /// Statuts §7.4 : ils reflètent le score, pas l'ancienneté ni la dépense.
  static String statutPour(int valeur) => switch (valeur) {
        < 40 => 'Exposé',
        < 70 => 'Couvert',
        < 85 => 'Protégé',
        _ => 'Blindé',
      };

  void mettreAJourScoreValeur(int valeur) {
    score = valeur;
    statutScore = statutPour(valeur);
    notifyListeners();
  }

  void majStatutCorrespondance(String id, String statut) {
    correspondances = [
      for (final c in correspondances)
        if (c.id == id) c.copierAvecStatut(statut) else c,
    ];
    notifyListeners();
  }

  /// Résultat de scan : si un critique est présent, bascule directe en urgence
  /// SANS séquence de révélation (§4.2, règle absolue).
  void recevoirResultats(List<Correspondance> resultats) {
    correspondances = resultats;
    if (resultats.any((c) => c.gravite == 'critique')) {
      _mode = ModeApp.urgence;
    }
    notifyListeners();
  }
}
