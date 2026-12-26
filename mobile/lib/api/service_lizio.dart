import 'dart:async';

import '../etat/etat_app.dart';
import 'client_api.dart';

class ResultatScan {
  const ResultatScan({
    required this.correspondances,
    required this.modeActuel,
    this.statut = 'termine',
  });

  final List<Correspondance> correspondances;
  final String modeActuel;

  /// termine | partiel (une source en panne) | echec (aucune n'a répondu).
  final String statut;

  /// Règle absolue (§4.2) : un critique annule la révélation et bascule en urgence.
  bool get critique =>
      modeActuel == 'urgence' || correspondances.any((c) => c.gravite == 'critique');
}

class Quete {
  Quete({
    required this.code,
    required this.parcours,
    required this.titre,
    required this.statut,
  });

  final String code;
  final String parcours;
  final String titre;
  String statut; // complete | disponible | verrouillee
}

/// Couche métier de l'app : parle à l'API liZio, ou fournit des données de
/// démonstration quand aucun backend n'est joignable (`modeDemo`).
///
/// Lois côté client : la seule image qui part vers l'API est la capture du
/// flux liveness, avec un jeton de titularité — jamais une image de galerie.
class ServiceLizio {
  ServiceLizio({ClientApi? api, this.modeDemo = true}) : api = api ?? ClientApi();

  final ClientApi api;
  final bool modeDemo;

  int _scoreDemo = 45;

  // ── Compte ─────────────────────────────────────────────────────────────────

  Future<void> demanderOtp(String telephone) async {
    if (modeDemo) return _attendre(400);
    await api.demanderOtp(telephone);
  }

  Future<void> connecter(String telephone, String code,
      {required bool consentement}) async {
    if (modeDemo) return _attendre(400);
    await api.verifierOtp(telephone, code, consentement: consentement);
  }

  // ── Scan (le moment signature, §4.2) ───────────────────────────────────────

  /// Lance la vérification de titularité puis le scan. [surSource] est appelé
  /// à chaque source qui répond, [surPortee] avec le cumul de pages réellement
  /// inspectées : les étiquettes et le compteur de l'animation reflètent des
  /// réponses réelles, jamais une fausse progression (règle d'or UI/UX §10.3).
  Future<ResultatScan> lancerScan({
    void Function(String source)? surSource,
    void Function(int pagesCumulees)? surPortee,
  }) async {
    if (modeDemo) {
      var cumul = 0;
      for (final (source, pages) in const [
        ('bing', 1_240_000),
        ('tineye', 860_000),
        ('lens', 410_000),
      ]) {
        await _attendre(700);
        cumul += pages;
        surSource?.call(source);
        surPortee?.call(cumul);
      }
      return ResultatScan(modeActuel: 'veille', correspondances: [
        const Correspondance(
          id: 'demo-1',
          urlSource: 'https://blog.example/article-2019',
          domaine: 'blog.example',
          gravite: 'surveiller',
          justification: 'Source non identifiée — à examiner.',
        ),
        const Correspondance(
          id: 'demo-2',
          urlSource: 'https://pinterest.com/epingle/9f2',
          domaine: 'pinterest.com',
          gravite: 'preoccupant',
          justification: "Un agrégateur d'images indexe cette photo.",
        ),
        const Correspondance(
          id: 'demo-3',
          urlSource: 'https://instagram.com/profil-copie',
          domaine: 'instagram.com',
          gravite: 'surveiller',
          justification: 'Présence sur un réseau social — vérifier que c\'est bien vous.',
        ),
      ]);
    }

    // TODO Lot 1 mobile : remplacer par le vrai flux liveness — capture caméra,
    // 3 défis ML Kit, embedding TFLite comparé au gabarit local, puis capture
    // transmise ci-dessous. Sans liveness réussi, aucun scan n'est possible.
    final jeton = await api.obtenirJetonTitularite(
      empreinteAppareil: 'appareil',
      defisTires: const ['rotation_gauche', 'clignement', 'sourire'],
      scoreVivacite: 0.9,
      scoreSimilarite: 0.9,
    );
    final corps = await api.lancerScan(const [], jeton);
    for (final source in (corps['scan']['sources_interrogees'] as List<dynamic>)) {
      surSource?.call(source as String);
    }
    return ResultatScan(
      modeActuel: corps['mode_actuel'] as String,
      statut: corps['scan']['statut'] as String,
      correspondances: [
        for (final c in corps['correspondances'] as List<dynamic>)
          Correspondance.depuisJson(c as Map<String, dynamic>),
      ],
    );
  }

  // ── Actions sur les correspondances ────────────────────────────────────────

  /// Retourne le texte de signalement généré.
  Future<String> signaler(String correspondanceId, String plateforme) async {
    if (modeDemo) {
      await _attendre(300);
      return "Signalement d'utilisation non consentie d'une image.\n"
          'Demande de retrait envoyée à $plateforme — numéro de suivi attribué.';
    }
    final corps = await api.signaler(correspondanceId, plateforme);
    return corps['texte_signalement'] as String;
  }

  Future<void> changerStatut(String correspondanceId, String statut) async {
    if (modeDemo) return _attendre(200);
    await api.changerStatutCorrespondance(correspondanceId, statut);
  }

  // ── Quêtes (prévention uniquement, §7) ─────────────────────────────────────

  final List<Quete> _quetesDemo = [
    Quete(code: 'verrouiller_comptes', parcours: 'fondations',
        titre: 'Passer ses profils sociaux en privé', statut: 'disponible'),
    Quete(code: 'activer_2fa', parcours: 'fondations',
        titre: 'Activer la double authentification', statut: 'verrouillee'),
    Quete(code: 'retirer_photos_anciennes', parcours: 'fondations',
        titre: 'Retirer les photos publiques anciennes', statut: 'verrouillee'),
    Quete(code: 'activer_veille', parcours: 'vigilance',
        titre: 'Activer la veille continue', statut: 'disponible'),
    Quete(code: 'ajouter_pseudonymes', parcours: 'vigilance',
        titre: 'Ajouter ses pseudonymes', statut: 'verrouillee'),
    Quete(code: 'proteger_proche', parcours: 'bouclier',
        titre: 'Protéger un proche', statut: 'disponible'),
    Quete(code: 'comprendre_droits', parcours: 'bouclier',
        titre: 'Comprendre ses droits', statut: 'verrouillee'),
  ];

  static const _effets = {'verrouiller_comptes': 25, 'activer_2fa': 20};

  Future<List<Quete>> obtenirQuetes() async {
    if (modeDemo) {
      await _attendre(200);
      return _quetesDemo;
    }
    final brut = await api.obtenirQuetes();
    return [
      for (final q in brut)
        Quete(
          code: q['code'] as String,
          parcours: q['parcours'] as String,
          titre: q['titre'] as String,
          statut: q['statut'] as String,
        ),
    ];
  }

  /// Retourne le nouveau score.
  Future<int> completerQuete(String code) async {
    if (modeDemo) {
      await _attendre(200);
      final quete = _quetesDemo.firstWhere((q) => q.code == code);
      quete.statut = 'complete';
      final suivante = _quetesDemo
          .where((q) => q.parcours == quete.parcours && q.statut == 'verrouillee')
          .firstOrNull;
      suivante?.statut = 'disponible';
      _scoreDemo += _effets[code] ?? 2;
      return _scoreDemo.clamp(0, 100);
    }
    final corps = await api.completerQuete(code);
    return corps['score'] as int;
  }

  // ── Protocole d'urgence (§4.4) — gratuit, sans condition ───────────────────

  /// Exécute l'action d'une étape du protocole ; [correspondances] sont les
  /// correspondances actives (les critiques sont traitées en priorité).
  Future<void> executerEtapeUrgence(
      String code, List<Correspondance> correspondances) async {
    if (modeDemo) return _attendre(500);
    final critiques =
        correspondances.where((c) => c.gravite == 'critique').toList();
    final cibles = critiques.isNotEmpty ? critiques : correspondances;
    switch (code) {
      case 'preuve':
        if (cibles.isNotEmpty) {
          await api.genererDossier([for (final c in cibles) c.id]);
        }
      case 'rediffusion':
        // TODO Lot 1 mobile : empreinte PDQ réelle calculée sur l'appareil —
        // l'image ne quitte jamais le téléphone (F2.4).
        break;
      case 'retrait':
        for (final c in cibles) {
          await api.signaler(c.id, 'hebergeur');
        }
      default:
        break;
    }
  }

  // ── Abonnements ────────────────────────────────────────────────────────────

  Future<void> souscrire(String plan, String moyen) async {
    if (modeDemo) return _attendre(600);
    await api.souscrire(plan, moyen);
    // La confirmation arrive par webhook côté serveur ; l'app resynchronise
    // le profil au prochain passage sur l'accueil.
  }

  Future<void> _attendre(int millisecondes) =>
      Future<void>.delayed(Duration(milliseconds: millisecondes));
}
