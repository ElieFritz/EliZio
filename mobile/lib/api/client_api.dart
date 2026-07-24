import 'dart:convert';

import 'package:http/http.dart' as http;

/// Client de l'API liZio.
///
/// Lois côté client : la seule route qui envoie une image est le scan, et
/// uniquement avec la capture issue du flux liveness + jeton de titularité.
/// Aucune image de la galerie ne doit jamais atteindre ce client (Loi 1).
class ClientApi {
  ClientApi({this.baseUrl = 'http://10.0.2.2:8000', http.Client? client})
      : _http = client ?? http.Client();

  final String baseUrl;
  final http.Client _http;
  String? jetonSession;

  Map<String, String> get _entetes => {
        'Content-Type': 'application/json',
        if (jetonSession != null) 'Authorization': 'Bearer $jetonSession',
      };

  Future<void> demanderOtp(String telephone) async {
    await _post('/comptes/otp/demander', {'telephone': telephone});
  }

  Future<Map<String, dynamic>> verifierOtp(
      String telephone, String code, {required bool consentement}) async {
    final corps = await _post('/comptes/otp/verifier',
        {'telephone': telephone, 'code': code, 'consentement': consentement});
    jetonSession = corps['jeton'] as String;
    return corps['utilisateur'] as Map<String, dynamic>;
  }

  Future<void> enroler(String vecteurChiffreBase64) async {
    final reponse = await _http.put(
      Uri.parse('$baseUrl/gabarits'),
      headers: _entetes,
      body: jsonEncode({
        'vecteur_chiffre': vecteurChiffreBase64,
        'version_modele': 'mobilefacenet-v1',
        'algo_chiffrement': 'aes-256-gcm',
      }),
    );
    _verifier(reponse);
  }

  Future<String> obtenirJetonTitularite({
    required String empreinteAppareil,
    required List<String> defisTires,
    required double scoreVivacite,
    required double scoreSimilarite,
  }) async {
    final corps = await _post('/verifications', {
      'empreinte_appareil': empreinteAppareil,
      'defis_tires': defisTires,
      'score_vivacite': scoreVivacite,
      'score_similarite': scoreSimilarite,
    });
    return corps['jeton_titularite'] as String;
  }

  /// Envoie la capture liveness — jamais une autre image (Loi 1).
  Future<Map<String, dynamic>> lancerScan(
      List<int> captureLiveness, String jetonTitularite) async {
    final requete = http.MultipartRequest('POST', Uri.parse('$baseUrl/scans'))
      ..headers.addAll({
        if (jetonSession != null) 'Authorization': 'Bearer $jetonSession',
        'X-Jeton-Titularite': jetonTitularite,
      })
      ..files.add(http.MultipartFile.fromBytes('image_live', captureLiveness,
          filename: 'capture.jpg'));
    final reponse = await http.Response.fromStream(await requete.send());
    _verifier(reponse);
    return jsonDecode(utf8.decode(reponse.bodyBytes)) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> obtenirScore() => _get('/score');

  Future<List<dynamic>> obtenirQuetes() async =>
      (await _getBrut('/quetes')) as List<dynamic>;

  Future<Map<String, dynamic>> completerQuete(String code) =>
      _postVide('/quetes/$code/completer');

  Future<Map<String, dynamic>> activerUrgence() => _postVide('/urgence/activer');

  Future<Map<String, dynamic>> terminerUrgence() => _postVide('/urgence/terminer');

  Future<Map<String, dynamic>> signaler(String correspondanceId, String plateforme) =>
      _post('/correspondances/$correspondanceId/retraits', {'plateforme': plateforme});

  Future<Map<String, dynamic>> changerStatutCorrespondance(
      String correspondanceId, String statut) async {
    final reponse = await _http.patch(
      Uri.parse('$baseUrl/correspondances/$correspondanceId'),
      headers: _entetes,
      body: jsonEncode({'statut': statut}),
    );
    _verifier(reponse);
    return jsonDecode(utf8.decode(reponse.bodyBytes)) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> genererDossier(List<String> correspondanceIds) =>
      _post('/dossiers-preuve', {'correspondance_ids': correspondanceIds});

  Future<Map<String, dynamic>> deposerEmpreinteNcii(String empreinte) =>
      _post('/ncii/empreintes',
          {'empreinte': empreinte, 'algo': 'pdq', 'consentement': true});

  Future<Map<String, dynamic>> souscrire(String plan, String moyen) =>
      _post('/abonnements', {'plan': plan, 'moyen_paiement': moyen});

  // ── Aides internes ─────────────────────────────────────────────────────────

  Future<Map<String, dynamic>> _post(String chemin, Map<String, dynamic> corps) async {
    final reponse = await _http.post(Uri.parse('$baseUrl$chemin'),
        headers: _entetes, body: jsonEncode(corps));
    _verifier(reponse);
    if (reponse.body.isEmpty) return const {};
    return jsonDecode(utf8.decode(reponse.bodyBytes)) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> _postVide(String chemin) async {
    final reponse =
        await _http.post(Uri.parse('$baseUrl$chemin'), headers: _entetes);
    _verifier(reponse);
    return jsonDecode(utf8.decode(reponse.bodyBytes)) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> _get(String chemin) async =>
      (await _getBrut(chemin)) as Map<String, dynamic>;

  Future<dynamic> _getBrut(String chemin) async {
    final reponse =
        await _http.get(Uri.parse('$baseUrl$chemin'), headers: _entetes);
    _verifier(reponse);
    return jsonDecode(utf8.decode(reponse.bodyBytes));
  }

  void _verifier(http.Response reponse) {
    if (reponse.statusCode >= 400) {
      throw ErreurApi(reponse.statusCode, reponse.body);
    }
  }
}

class ErreurApi implements Exception {
  ErreurApi(this.statut, this.corps);
  final int statut;
  final String corps;

  /// 402 : limite du plan — jamais affiché pendant un protocole d'urgence.
  bool get limiteDePlan => statut == 402;

  @override
  String toString() => 'ErreurApi($statut)';
}
