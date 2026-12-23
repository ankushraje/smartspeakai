import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/core/widgets/status_views.dart';

class SpeakScreen extends ConsumerStatefulWidget {
  const SpeakScreen({super.key});

  @override
  ConsumerState<SpeakScreen> createState() => _SpeakScreenState();
}

class _SpeakScreenState extends ConsumerState<SpeakScreen> {
  final _text = TextEditingController(
    text: 'Mala English bolayla shikaycha aahe.',
  );
  String? _result;
  String? _error;
  bool _busy = false;

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _runMock() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final language = ref.read(sessionProvider).profile?.nativeLanguageCode;
      final data = await ref
          .read(repositoryProvider)
          .mockTranslate(_text.text.trim(), language);
      setState(() {
        _result =
            '${data['mock_label']}\n\n${data['corrected_english']}\n\n${data['explanation']}';
      });
    } catch (error) {
      setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Speak')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const MockBanner(
            message: 'Development mock. Live AI, speech-to-text, and recording upload are not configured. No pronunciation score is shown.',
          ),
          TextField(
            controller: _text,
            minLines: 2,
            maxLines: 4,
            decoration: const InputDecoration(labelText: 'Try a sentence'),
          ),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: _busy ? null : _runMock,
            child: Text(_busy ? 'Checking…' : 'Show labelled mock reply'),
          ),
          const SizedBox(height: 8),
          OutlinedButton(
            onPressed: () {
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(
                  content: Text(
                    'Recording is unavailable until speech-to-text and storage are configured.',
                  ),
                ),
              );
            },
            child: const Text('Record a response'),
          ),
          if (_error != null) ...[
            const SizedBox(height: 12),
            Text(
              _error!,
              style: TextStyle(color: Theme.of(context).colorScheme.error),
            ),
          ],
          if (_result != null) ...[const SizedBox(height: 12), Text(_result!)],
        ],
      ),
    );
  }
}
