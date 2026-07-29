import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/service_lizio.dart';
import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';

class EtapeProtocole {
  const EtapeProtocole(this.code, this.titre, this.contenu, this.action);
  final String code;
  final String titre;
  final String contenu;
  final String action;
}

const protocole = [
  EtapeProtocole(
    'respire',
    'Respire.',
    "Ce n'est pas ta faute. C'est illégal. Ça se retire.",
    "J'ai compris",
  ),
  EtapeProtocole(
    'preuve',
    'On fige la preuve.',
    'Un dossier horodaté est généré : captures, adresses, empreintes numériques.',
    'Générer le dossier',
  ),
  EtapeProtocole(
    'rediffusion',
    'On bloque la rediffusion.',
    "Une empreinte de l'image est calculée sur ton téléphone. "
        "L'image ne quitte jamais ton appareil.",
    "Envoyer l'empreinte",
  ),
  EtapeProtocole(
    'retrait',
    'On demande le retrait.',
    'Les signalements sont générés plateforme par plateforme, avec un numéro de suivi.',
    'Envoyer les signalements',
  ),
  EtapeProtocole(
    'apres',
    'Et après.',
    'Recours légal local, associations partenaires, procédure de plainte.',
    'Terminer',
  ),
];

/// Le Couloir d'urgence (UI/UX §13.2, §14.6) : chambre profonde, safelight
/// éteint (overlay global), une action par écran, fondus 120 ms uniquement,
/// aucune carte, aucun ornement, aucune proposition commerciale. AAA.
class EcranProtocoleUrgence extends StatefulWidget {
  const EcranProtocoleUrgence({super.key});

  @override
  State<EcranProtocoleUrgence> createState() => _EcranProtocoleUrgenceEtat();
}

class _EcranProtocoleUrgenceEtat extends State<EcranProtocoleUrgence> {
  int _etape = 0;
  bool _actionEnCours = false;

  Future<void> _suivant() async {
    // Exécute l'action de l'étape (dossier, empreinte, signalements) avant
    // d'avancer. Le couloir ne se bloque JAMAIS sur une erreur réseau :
    // l'étape reste rejouable, la progression continue.
    setState(() => _actionEnCours = true);
    try {
      await context.read<ServiceLizio>().executerEtapeUrgence(
            protocole[_etape].code,
            context.read<EtatApp>().correspondances,
          );
    } catch (_) {
      // Silencieux : aucune alerte anxiogène pendant le protocole.
    }
    if (!mounted) return;
    setState(() => _actionEnCours = false);

    if (_etape < protocole.length - 1) {
      setState(() => _etape += 1);
    } else {
      context.read<EtatApp>().revenirEnVeille();
      Navigator.of(context).pop();
    }
  }

  @override
  Widget build(BuildContext context) {
    final etape = protocole[_etape];
    return Scaffold(
      backgroundColor: Couleurs.chambreProfonde,
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Le seul mouvement toléré : la progression réelle des 5 étapes.
              LinearProgressIndicator(
                value: (_etape + 1) / protocole.length,
                backgroundColor: Couleurs.bac,
                color: Couleurs.brume,
                minHeight: 4,
              ),
              const Spacer(),
              AnimatedSwitcher(
                // Fondus 120 ms uniquement — aucun autre mouvement (§13.2).
                duration: const Duration(milliseconds: 120),
                child: Column(
                  key: ValueKey(_etape),
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      etape.titre,
                      // Typographie plus grande, plus aérée, AAA (§13.2).
                      style: const TextStyle(
                        fontSize: 32,
                        height: 1.10,
                        fontWeight: FontWeight.w600,
                        letterSpacing: -0.64,
                        color: Couleurs.argent,
                      ),
                    ),
                    const SizedBox(height: 16),
                    Text(
                      etape.contenu,
                      style: const TextStyle(
                          fontSize: 19, height: 1.6, color: Couleurs.argent),
                    ),
                  ],
                ),
              ),
              const Spacer(),
              // Une seule action par écran. Aucun paywall ici, jamais.
              FilledButton(
                key: const Key('action-protocole'),
                style: FilledButton.styleFrom(
                  backgroundColor: Couleurs.argent,
                  foregroundColor: Couleurs.chambreProfonde,
                  minimumSize: const Size.fromHeight(56),
                ),
                onPressed: _actionEnCours ? null : _suivant,
                child: _actionEnCours
                    ? const SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(
                            strokeWidth: 2, color: Couleurs.chambreProfonde),
                      )
                    : Text(etape.action),
              ),
              const SizedBox(height: 8),
              if (_etape == protocole.length - 1)
                Center(
                  child: TextButton(
                    key: const Key('je-vais-mieux'),
                    onPressed: () {
                      context.read<EtatApp>().revenirEnVeille();
                      Navigator.of(context).pop();
                    },
                    child: const Text('Je vais mieux',
                        style: TextStyle(color: Couleurs.brume)),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
