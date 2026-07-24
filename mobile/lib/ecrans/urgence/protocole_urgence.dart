import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../etat/etat_app.dart';
import '../../theme/couleurs.dart';

class EtapeProtocole {
  const EtapeProtocole(this.titre, this.contenu, this.action);
  final String titre;
  final String contenu;
  final String action;
}

const protocole = [
  EtapeProtocole(
    'Respire.',
    "Ce n'est pas ta faute. C'est illégal. Ça se retire.",
    "J'ai compris",
  ),
  EtapeProtocole(
    'On fige la preuve.',
    'Un dossier horodaté est généré : captures, adresses, empreintes numériques.',
    'Générer le dossier',
  ),
  EtapeProtocole(
    'On bloque la rediffusion.',
    "Une empreinte de l'image est calculée sur ton téléphone. "
        "L'image ne quitte jamais ton appareil.",
    "Envoyer l'empreinte",
  ),
  EtapeProtocole(
    'On demande le retrait.',
    'Les signalements sont générés plateforme par plateforme, avec un numéro de suivi.',
    'Envoyer les signalements',
  ),
  EtapeProtocole(
    'Et après.',
    'Recours légal local, associations partenaires, procédure de plainte.',
    'Terminer',
  ),
];

/// Protocole d'urgence (§4.4) : un écran par étape, progression linéaire,
/// aucune navigation latérale, aucun mouvement, aucune proposition commerciale.
class EcranProtocoleUrgence extends StatefulWidget {
  const EcranProtocoleUrgence({super.key});

  @override
  State<EcranProtocoleUrgence> createState() => _EcranProtocoleUrgenceEtat();
}

class _EcranProtocoleUrgenceEtat extends State<EcranProtocoleUrgence> {
  int _etape = 0;

  void _suivant() {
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
    final texte = Theme.of(context).textTheme;
    return Theme(
      data: ThemeData(
        useMaterial3: true,
        scaffoldBackgroundColor: Couleurs.nuit,
        colorScheme: const ColorScheme.dark(
          primary: Couleurs.indigoClair,
          surface: Color(0xFF181C30),
        ),
      ),
      child: Scaffold(
        backgroundColor: Couleurs.nuit,
        body: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Progression linéaire visible, sans chiffre anxiogène.
                LinearProgressIndicator(
                  value: (_etape + 1) / protocole.length,
                  backgroundColor: const Color(0xFF181C30),
                  color: Couleurs.indigoClair,
                  minHeight: 4,
                ),
                const Spacer(),
                AnimatedSwitcher(
                  // Fondus 120 ms uniquement — aucun mouvement (§2).
                  duration: const Duration(milliseconds: 120),
                  child: Column(
                    key: ValueKey(_etape),
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(etape.titre,
                          style: texte.displaySmall
                              ?.copyWith(color: Couleurs.texteUrgence) ??
                              const TextStyle(color: Couleurs.texteUrgence)),
                      const SizedBox(height: 16),
                      Text(etape.contenu,
                          style: texte.bodyLarge
                              ?.copyWith(color: Couleurs.texteUrgence) ??
                              const TextStyle(color: Couleurs.texteUrgence)),
                    ],
                  ),
                ),
                const Spacer(),
                // Une seule action par écran. Aucun paywall ici, jamais (§9.2).
                FilledButton(
                  key: const Key('action-protocole'),
                  style: FilledButton.styleFrom(
                    backgroundColor: Couleurs.indigoClair,
                    foregroundColor: Couleurs.nuit,
                    minimumSize: const Size.fromHeight(56),
                  ),
                  onPressed: _suivant,
                  child: Text(etape.action),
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
      ),
    );
  }
}
