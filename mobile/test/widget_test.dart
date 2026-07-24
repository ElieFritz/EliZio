import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';

import 'package:lizio/ecrans/accueil.dart';
import 'package:lizio/ecrans/onboarding/onboarding.dart';
import 'package:lizio/etat/etat_app.dart';
import 'package:lizio/theme/couleurs.dart';
import 'package:lizio/theme/themes.dart';

Widget _application(EtatApp etat, Widget accueil) => ChangeNotifierProvider.value(
      value: etat,
      child: Consumer<EtatApp>(
        builder: (context, etat, _) => MaterialApp(
          theme: etat.enUrgence ? themeUrgence : themeVeille,
          home: accueil,
        ),
      ),
    );

void main() {
  testWidgets('accueil : score affiché et bouton urgence permanent en bas',
      (tester) async {
    final etat = EtatApp();
    await tester.pumpWidget(_application(etat, const EcranAccueil()));

    expect(find.text('45'), findsOneWidget);
    expect(find.text('Couvert'), findsOneWidget);
    // Le bouton d'urgence n'est jamais enterré dans un menu (§2).
    expect(find.byKey(const Key('bouton-urgence')), findsOneWidget);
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
