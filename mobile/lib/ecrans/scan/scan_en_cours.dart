import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/service_lizio.dart';
import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';
import '../../theme/themes.dart';
import '../urgence/protocole_urgence.dart';
import 'resultats.dart';

/// LE Scan (UI/UX §14.3) — le sommet de l'app. Mise en scène, pas masquée :
/// disque central, anneaux concentriques dans le dégradé Faisceau, familles
/// de sources qui s'allument sur réponse RÉELLE, compteur de portée, champ de
/// pastilles nominatives (jamais de logos, jamais de plateformes privées).
///
/// Règle absolue : un résultat critique annule la Révélation — fondu simple
/// vers le couloir d'urgence.
class EcranScanEnCours extends StatefulWidget {
  const EcranScanEnCours({super.key});

  @override
  State<EcranScanEnCours> createState() => _EcranScanEnCoursEtat();
}

/// Familles de sources (§14.3) : étiquette affichée + pastilles nominatives.
/// « Publics » est toujours visible sur les réseaux sociaux — liZio n'entre
/// jamais dans un compte privé, et le design le dit.
const _familles = <String, (String, List<String>)>{
  'bing': ('Web ouvert', ['forums & blogs', 'sites d\'actualité']),
  'tineye': ('Index d\'images inversées', ['republications', 'recadrages']),
  'lens': (
    'Réseaux sociaux publics',
    ['facebook.com', 'instagram.com', 'tiktok.com', 'x.com', 'youtube.com'],
  ),
};

class _EcranScanEnCoursEtat extends State<EcranScanEnCours>
    with SingleTickerProviderStateMixin {
  late final AnimationController _anneaux;
  final List<String> _sourcesRepondues = [];
  final Set<String> _pastillesAllumees = {};
  int _pagesInspectees = 0;

  @override
  void initState() {
    super.initState();
    _anneaux = AnimationController(
        vsync: this, duration: const Duration(milliseconds: 2400));
    WidgetsBinding.instance.addPostFrameCallback((_) {
      // prefers-reduced-motion (§17) : les anneaux dégradent en statique.
      if (!MediaQuery.of(context).disableAnimations) {
        _anneaux.repeat();
      }
      _lancer();
    });
  }

  Future<void> _lancer() async {
    final service = context.read<ServiceLizio>();
    final etat = context.read<EtatApp>();

    final resultat = await service.lancerScan(
      surSource: _sourceRepond,
      surPortee: (pages) {
        if (mounted) setState(() => _pagesInspectees = pages);
      },
    );
    if (!mounted) return;

    // Aucune source n'a répondu : on garde les correspondances déjà connues.
    if (resultat.statut != 'echec') {
      etat.recevoirResultats(resultat.correspondances); // urgence si critique
    }

    if (resultat.critique) {
      // On ne met jamais en scène la découverte d'un drame : fondu simple.
      Navigator.of(context).pushReplacement(PageRouteBuilder(
        pageBuilder: (_, _, _) => const EcranProtocoleUrgence(),
        transitionsBuilder: (_, animation, _, enfant) =>
            FadeTransition(opacity: animation, child: enfant),
        transitionDuration: const Duration(milliseconds: 400),
      ));
      return;
    }

    Navigator.of(context).pushReplacement(MaterialPageRoute(
        builder: (_) => EcranResultats(statutScan: resultat.statut)));
  }

  void _sourceRepond(String source) {
    if (!mounted) return;
    setState(() => _sourcesRepondues.add(source));
    // Les pastilles de la famille s'allument avec 110 ms de décalage :
    // on voit le filet se refermer (§14.3).
    final pastilles = _familles[source]?.$2 ?? const <String>[];
    for (final (index, pastille) in pastilles.indexed) {
      Future<void>.delayed(Duration(milliseconds: 110 * index), () {
        if (mounted) setState(() => _pastillesAllumees.add(pastille));
      });
    }
  }

  @override
  void dispose() {
    _anneaux.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final texte = Theme.of(context).textTheme;
    final toutesPastilles = [
      for (final famille in _familles.values) ...famille.$2,
    ];
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            children: [
              const Spacer(),
              SizedBox(
                width: 260,
                height: 260,
                child: AnimatedBuilder(
                  animation: _anneaux,
                  builder: (_, _) => CustomPaint(
                    painter: _PeintrePropagation(fraction: _anneaux.value),
                  ),
                ),
              ),
              const SizedBox(height: 20),
              Text('ON CHERCHE OÙ TU APPARAIS',
                  style: styleMono.copyWith(color: Couleurs.brume)),
              const SizedBox(height: 16),
              // Le compteur de portée : il matérialise l'ampleur du travail.
              if (_pagesInspectees > 0) ...[
                TweenAnimationBuilder<double>(
                  tween: Tween(end: _pagesInspectees.toDouble()),
                  duration: const Duration(milliseconds: 600),
                  curve: Curves.easeInOutCubic,
                  builder: (_, valeur, _) => Text(
                    _formatterPortee(valeur.round()),
                    style: texte.displaySmall,
                  ),
                ),
                Text('PAGES INSPECTÉES',
                    style: styleMicro.copyWith(color: Couleurs.brumeBasse)),
                const SizedBox(height: 16),
              ],
              // Étiquettes de familles : uniquement des réponses réelles.
              Wrap(
                spacing: 8,
                runSpacing: 8,
                alignment: WrapAlignment.center,
                children: [
                  for (final MapEntry(key: source, value: famille)
                      in _familles.entries)
                    EtiquetteFamille(
                      key: Key('source-$source'),
                      libelle: famille.$1,
                      allumee: _sourcesRepondues.contains(source),
                    ),
                ],
              ),
              const SizedBox(height: 16),
              // Le champ de pastilles nominatives — noms de domaine, jamais
              // de logos ; jamais de messageries privées (§14.3).
              Wrap(
                spacing: 8,
                runSpacing: 6,
                alignment: WrapAlignment.center,
                children: [
                  for (final (index, pastille) in toutesPastilles.indexed)
                    _Pastille(
                      libelle: pastille,
                      allumee: _pastillesAllumees.contains(pastille),
                      plan: index % 3,
                    ),
                ],
              ),
              const Spacer(),
            ],
          ),
        ),
      ),
    );
  }

  String _formatterPortee(int pages) {
    if (pages >= 1_000_000) {
      final millions = pages / 1_000_000;
      return '${millions.toStringAsFixed(millions >= 10 ? 0 : 1).replaceAll('.', ',')} M';
    }
    if (pages >= 1_000) return '${(pages / 1_000).round()} k';
    return '$pages';
  }
}

/// Étiquette de famille de sources : ne s'allume que sur une réponse réelle ;
/// indisponible = grisée, jamais simulée (§14.3). Publique pour les tests.
class EtiquetteFamille extends StatelessWidget {
  const EtiquetteFamille(
      {super.key, required this.libelle, required this.allumee});

  final String libelle;
  final bool allumee;

  @override
  Widget build(BuildContext context) {
    return AnimatedContainer(
      duration: const Duration(milliseconds: 160),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: allumee ? Couleurs.bacHaut : Colors.transparent,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(
            color: allumee ? Couleurs.faisceau : Couleurs.brumeBasse),
      ),
      child: Text(
        libelle,
        style: TextStyle(
          fontSize: 13,
          color: allumee ? Couleurs.argent : Couleurs.brumeBasse,
        ),
      ),
    );
  }
}

class _Pastille extends StatelessWidget {
  const _Pastille(
      {required this.libelle, required this.allumee, required this.plan});

  final String libelle;
  final bool allumee;

  /// Trois plans de profondeur : les lointaines plus petites et estompées.
  final int plan;

  @override
  Widget build(BuildContext context) {
    final echelle = [1.0, 0.88, 0.76][plan];
    return AnimatedOpacity(
      duration: const Duration(milliseconds: 160),
      opacity: allumee ? [1.0, 0.75, 0.55][plan] : 0.25,
      child: Transform.scale(
        scale: echelle,
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 5,
              height: 5,
              decoration: BoxDecoration(
                color: allumee ? Couleurs.safelight : Couleurs.brumeBasse,
                shape: BoxShape.circle,
              ),
            ),
            const SizedBox(width: 5),
            Text(libelle,
                style: styleMono.copyWith(fontSize: 11, color: Couleurs.brume)),
          ],
        ),
      ),
    );
  }
}

class _PeintrePropagation extends CustomPainter {
  _PeintrePropagation({required this.fraction});

  final double fraction;

  @override
  void paint(Canvas canvas, Size size) {
    final centre = size.center(Offset.zero);
    final rayonMax = size.width / 2;

    // Le visage capturé, réduit en un disque lumineux central (§14.3).
    canvas.drawCircle(
      centre,
      38,
      Paint()
        ..shader = Couleurs.degradeFaisceau
            .createShader(Rect.fromCircle(center: centre, radius: 38)),
    );

    // Anneaux concentriques dans le dégradé Faisceau — le seul dégradé de
    // l'app, réservé à ce moment (§4.4).
    for (var i = 0; i < 3; i++) {
      final phase = (fraction + i / 3) % 1.0;
      final rayon = 38 + phase * (rayonMax - 38);
      final opacite = math.max((1 - phase) * 0.55, 0.03);
      final teinte = LinearGradient(colors: [
        Couleurs.faisceau.withValues(alpha: opacite),
        Couleurs.faisceauHalo.withValues(alpha: opacite),
      ]);
      canvas.drawCircle(
        centre,
        rayon,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.5
          ..shader =
              teinte.createShader(Rect.fromCircle(center: centre, radius: rayon)),
      );
    }
  }

  @override
  bool shouldRepaint(_PeintrePropagation ancien) => ancien.fraction != fraction;
}
