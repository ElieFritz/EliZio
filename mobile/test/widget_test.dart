import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';

import 'package:lizio/api/service_lizio.dart';
import 'package:lizio/ecrans/abonnements/abonnements.dart';
import 'package:lizio/ecrans/accueil.dart';
import 'package:lizio/ecrans/compte/connexion.dart';
import 'package:lizio/ecrans/onboarding/onboarding.dart';
import 'package:lizio/ecrans/quetes/quetes.dart';
import 'package:lizio/ecrans/scan/resultats.dart';
import 'package:lizio/ecrans/scan/scan_en_cours.dart';
import 'package:lizio/etat/etat_app.dart';
import 'package:lizio/theme/couleurs.dart';
import 'package:lizio/theme/themes.dart';

Widget _application(EtatApp etat, Widget accueil, {ServiceLizio? service}) =>
    MultiProvider(
      providers: [
        ChangeNotifierProvider.value(value: etat),
        Provider.value(value: service ?? ServiceLizio(modeDemo: true)),
      ],
      child: Consumer<EtatApp>(
        builder: (context, etat, _) => MaterialApp(
          theme: etat.enUrgence ? themeUrgence : themeVeille,
          home: accueil,
        ),
      ),
    );

/// Service de test : un scan qui trouve un résultat critique.
class ServiceScanCritique extends ServiceLizio {
  ServiceScanCritique() : super(modeDemo: true);

  @override
  Future<ResultatScan> lancerScan({void Function(String source)? surSource}) async {
    surSource?.call('tineye');
    return const ResultatScan(modeActuel: 'urgence', correspondances: [
      Correspondance(
        id: 'critique-1',
        urlSource: 'https://fuite.example/x',
        domaine: 'fuite.example',
        gravite: 'critique',
        justification: '',
      ),
    ]);
  }
}

void main() {
  testWidgets('accueil : score affiché et bouton urgence permanent en bas',
      (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranAccueil()));

    expect(find.text('45'), findsOneWidget);
    expect(find.text('Couvert'), findsOneWidget);
    // Le bouton d'urgence n'est jamais enterré dans un menu (§2).
    expect(find.byKey(const Key('bouton-urgence')), findsOneWidget);
    expect(find.byKey(const Key('scanner-maintenant')), findsOneWidget);
  });

  testWidgets('protocole urgence : 5 étapes linéaires puis retour en veille',
      (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranAccueil()));

    await tester.tap(find.byKey(const Key('bouton-urgence')));
    await tester.pumpAndSettle();

    expect(etat.enUrgence, isTrue);
    expect(find.text('Respire.'), findsOneWidget);
    // Aucune trace de gamification pendant l'urgence (§2).
    expect(find.text('Pour progresser'), findsNothing);

    for (final titre in [
      'On fige la preuve.',
      'On bloque la rediffusion.',
      'On demande le retrait.',
      'Et après.',
    ]) {
      await tester.tap(find.byKey(const Key('action-protocole')));
      await tester.pumpAndSettle();
      expect(find.text(titre), findsOneWidget);
    }

    // Dernière étape : « Terminer » restaure le Mode Veille.
    await tester.tap(find.byKey(const Key('action-protocole')));
    await tester.pumpAndSettle();
    expect(etat.enUrgence, isFalse);
    expect(find.byKey(const Key('bouton-urgence')), findsOneWidget);
  });

  testWidgets('le pacte exige le consentement explicite avant de continuer',
      (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranPacte()));

    final bouton =
        tester.widget<FilledButton>(find.widgetWithText(FilledButton, 'Continuer'));
    expect(bouton.onPressed, isNull); // désactivé sans consentement

    await tester.tap(find.byKey(const Key('consentement')));
    await tester.pump();
    final boutonActif =
        tester.widget<FilledButton>(find.widgetWithText(FilledButton, 'Continuer'));
    expect(boutonActif.onPressed, isNotNull);
  });

  testWidgets('connexion : téléphone puis code, en mode démo', (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranTelephone()));

    await tester.enterText(
        find.byKey(const Key('champ-telephone')), '+237600000001');
    await tester.tap(find.byKey(const Key('envoyer-code')));
    await tester.pumpAndSettle();
    expect(find.text('Le code reçu'), findsOneWidget);

    await tester.enterText(find.byKey(const Key('champ-code')), '123456');
    await tester.tap(find.byKey(const Key('verifier-code')));
    await tester.pumpAndSettle();
    expect(find.text('Enrôlement'), findsOneWidget);
  });

  testWidgets(
      'scan : étiquettes de sources réelles puis révélation des résultats',
      (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranScanEnCours()));
    await tester.pump(); // démarrage post-frame

    // Les étiquettes apparaissent au fil des réponses réelles (§4.2).
    await tester.pump(const Duration(milliseconds: 750));
    expect(find.byKey(const Key('source-tineye')), findsOneWidget);
    expect(find.byKey(const Key('source-lens')), findsNothing);

    await tester.pump(const Duration(milliseconds: 750));
    await tester.pump(const Duration(milliseconds: 750));
    await tester.pump(const Duration(milliseconds: 400)); // navigation
    await tester.pumpAndSettle(); // révélation (finie : 900 ms budget)

    expect(find.text('3 correspondance(s)'), findsOneWidget);
    expect(etat.correspondances.length, 3);
    expect(etat.enUrgence, isFalse);
  });

  testWidgets(
      'règle absolue : un critique annule la révélation et bascule en urgence',
      (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranScanEnCours(),
        service: ServiceScanCritique()));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 450)); // fondu 400 ms
    await tester.pumpAndSettle();

    expect(etat.enUrgence, isTrue);
    expect(find.text('Respire.'), findsOneWidget);
    // Jamais de mise en scène de la découverte d'un drame (§4.2).
    expect(find.textContaining('correspondance(s)'), findsNothing);
  });

  testWidgets('quêtes : le chemin se débloque dans l\'ordre et le score monte',
      (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranQuetes()));
    await tester.pumpAndSettle();

    ListTile tuile(String code) =>
        tester.widget<ListTile>(find.byKey(Key('quete-$code')));
    expect(tuile('verrouiller_comptes').enabled, isTrue);
    expect(tuile('activer_2fa').enabled, isFalse); // verrouillée

    await tester.tap(find.byKey(const Key('quete-verrouiller_comptes')));
    await tester.pumpAndSettle();

    expect(etat.score, 70); // +25 verrouillage des comptes
    expect(tuile('activer_2fa').enabled, isTrue); // débloquée
  });

  testWidgets('résultats : signaler passe par le choix de plateforme',
      (tester) async {
    final etat = EtatApp();
    etat.recevoirResultats(const [
      Correspondance(
        id: 'p1',
        urlSource: 'https://pinterest.com/x',
        domaine: 'pinterest.com',
        gravite: 'preoccupant',
        justification: '',
      ),
    ]);
    await tester.pumpWidget(_application(etat, const EcranResultats()));
    await tester.pumpAndSettle();

    await tester.tap(find.byKey(const Key('action-p1'))); // action primaire : Signaler
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('plateforme-hebergeur')));
    await tester.pumpAndSettle();

    // Dialogue de confirmation + statut déjà posé sur la carte.
    expect(find.text('Signalement envoyé'), findsNWidgets(2));
    await tester.tap(find.text('Fermer'));
    await tester.pumpAndSettle();

    // La carte porte désormais le statut, l'action primaire a disparu.
    expect(find.text('Signalement envoyé'), findsOneWidget);
    expect(find.byKey(const Key('action-p1')), findsNothing);
    expect(etat.correspondances.single.statut, 'signale');
  });

  testWidgets('aucune offre commerciale en Mode Urgence', (tester) async {
    final etat = EtatApp()..basculerEnUrgence();
    await tester.pumpWidget(_application(etat, const EcranAbonnements()));

    expect(find.textContaining('Pas maintenant.'), findsOneWidget);
    expect(find.byKey(const Key('choisir-protection')), findsNothing);
  });

  test('un résultat critique bascule en urgence sans séquence de révélation', () {
    final etat = EtatApp();
    etat.recevoirResultats(const [
      Correspondance(
        id: '1',
        urlSource: 'https://exemple.test/x',
        domaine: 'exemple.test',
        gravite: 'critique',
        justification: '',
      ),
    ]);
    expect(etat.enUrgence, isTrue);
  });

  test('le thème urgence est un fond nuit', () {
    expect(themeUrgence.scaffoldBackgroundColor, Couleurs.nuit);
    expect(themeVeille.scaffoldBackgroundColor, Couleurs.argent);
  });
}
