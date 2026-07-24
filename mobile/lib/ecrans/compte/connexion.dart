import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../api/client_api.dart';
import '../../api/service_lizio.dart';
import '../onboarding/onboarding.dart';

/// Création de compte : téléphone + OTP (F1.1). Pas d'email.
/// Le consentement au pacte a été donné sur l'écran précédent ; il est
/// transmis (et horodaté côté serveur) à la vérification du code.
class EcranTelephone extends StatefulWidget {
  const EcranTelephone({super.key});

  @override
  State<EcranTelephone> createState() => _EcranTelephoneEtat();
}

class _EcranTelephoneEtat extends State<EcranTelephone> {
  final _controleur = TextEditingController();
  bool _envoiEnCours = false;
  String? _erreur;

  Future<void> _envoyer() async {
    final telephone = _controleur.text.trim();
    if (telephone.length < 9) {
      setState(() => _erreur = 'Numéro invalide.');
      return;
    }
    setState(() {
      _envoiEnCours = true;
      _erreur = null;
    });
    try {
      await context.read<ServiceLizio>().demanderOtp(telephone);
      if (!mounted) return;
      Navigator.of(context).push(MaterialPageRoute(
          builder: (_) => EcranCodeOtp(telephone: telephone)));
    } on ErreurApi catch (erreur) {
      setState(() => _erreur = erreur.statut == 429
          ? 'Un code vient d\'être envoyé — patiente une minute.'
          : 'Envoi impossible — réessaie.');
    } finally {
      if (mounted) setState(() => _envoiEnCours = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Ton numéro'), backgroundColor: Colors.transparent),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('On t\'envoie un code par SMS.',
                  style: Theme.of(context).textTheme.bodyLarge),
              const SizedBox(height: 16),
              TextField(
                key: const Key('champ-telephone'),
                controller: _controleur,
                keyboardType: TextInputType.phone,
                decoration: InputDecoration(
                  hintText: '+237 6XX XX XX XX',
                  errorText: _erreur,
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
                ),
              ),
              const Spacer(),
              FilledButton(
                key: const Key('envoyer-code'),
                style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(56)),
                onPressed: _envoiEnCours ? null : _envoyer,
                child: _envoiEnCours
                    ? const SizedBox(
                        width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Text('Recevoir un code'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class EcranCodeOtp extends StatefulWidget {
  const EcranCodeOtp({super.key, required this.telephone});

  final String telephone;

  @override
  State<EcranCodeOtp> createState() => _EcranCodeOtpEtat();
}

class _EcranCodeOtpEtat extends State<EcranCodeOtp> {
  final _controleur = TextEditingController();
  bool _verificationEnCours = false;
  String? _erreur;

  Future<void> _verifier() async {
    setState(() {
      _verificationEnCours = true;
      _erreur = null;
    });
    try {
      await context
          .read<ServiceLizio>()
          .connecter(widget.telephone, _controleur.text.trim(), consentement: true);
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
          MaterialPageRoute(builder: (_) => const EcranEnrolement()));
    } on ErreurApi {
      setState(() => _erreur = 'Code incorrect ou expiré.');
    } finally {
      if (mounted) setState(() => _verificationEnCours = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Le code reçu'), backgroundColor: Colors.transparent),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('Code envoyé au ${widget.telephone}.',
                  style: Theme.of(context).textTheme.bodyLarge),
              const SizedBox(height: 16),
              TextField(
                key: const Key('champ-code'),
                controller: _controleur,
                keyboardType: TextInputType.number,
                maxLength: 6,
                style: const TextStyle(fontSize: 24, letterSpacing: 8),
                decoration: InputDecoration(
                  hintText: '000000',
                  errorText: _erreur,
                  counterText: '',
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
                ),
              ),
              const Spacer(),
              FilledButton(
                key: const Key('verifier-code'),
                style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(56)),
                onPressed: _verificationEnCours ? null : _verifier,
                child: const Text('Vérifier'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
