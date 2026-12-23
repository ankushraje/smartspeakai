import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/core/widgets/status_views.dart';
import 'package:speaksmart_ai/data/models/models.dart';

class OnboardingScreen extends ConsumerStatefulWidget {
  const OnboardingScreen({super.key});

  @override
  ConsumerState<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends ConsumerState<OnboardingScreen> {
  int _step = 0;
  String? _language;
  String? _goal;
  String? _level;
  int? _minutes;
  String? _error;
  bool _busy = false;
  List<LanguageOption> _languages = [];
  List<GoalOption> _goals = [];
  List<PlacementQuestion> _questions = [];
  final Map<String, int> _answers = {};
  bool _loading = true;

  static const _levels = [
    ('beginner', 'Beginner'),
    ('elementary', 'Elementary'),
    ('intermediate', 'Intermediate'),
    ('upper_intermediate', 'Upper intermediate'),
    ('advanced', 'Advanced'),
  ];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final repo = ref.read(repositoryProvider);
      final languages = await repo.languages();
      final goals = await repo.goals();
      final questions = await repo.placementQuestions();
      setState(() {
        _languages = languages;
        _goals = goals;
        _questions = questions;
        _loading = false;
      });
    } catch (error) {
      setState(() {
        _error = error.toString();
        _loading = false;
      });
    }
  }

  Future<void> _saveAndFinish({required bool skipPlacement}) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final repo = ref.read(repositoryProvider);
      if (skipPlacement) {
        await repo.skipPlacement();
      } else {
        await repo.submitPlacement(_answers);
      }
      await repo.updateProfile({
        'native_language_code': _language,
        'learning_goal': _goal,
        'english_level': _level,
        'daily_goal_minutes': _minutes,
        'onboarding_completed': true,
      });
      await ref.read(sessionProvider.notifier).refreshProfile();
    } catch (error) {
      setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  bool get _canContinue {
    switch (_step) {
      case 0:
        return _language != null;
      case 1:
        return _goal != null;
      case 2:
        return _level != null;
      case 3:
        return _minutes != null;
      default:
        return true;
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading)
      return const Scaffold(body: LoadingView(label: 'Loading onboarding'));
    if (_languages.isEmpty && _error != null) {
      return Scaffold(
        body: ErrorView(message: _error!, onRetry: _load),
      );
    }
    return Scaffold(
      appBar: AppBar(title: Text('Step ${_step + 1} of 5')),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          if (_step == 0) ...[
            Text(
              'Which language should explanations use?',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 12),
            ..._languages.map(
              (language) => RadioListTile<String>(
                title: Text('${language.nativeName} · ${language.englishName}'),
                value: language.code,
                groupValue: _language,
                onChanged: (value) => setState(() => _language = value),
              ),
            ),
          ],
          if (_step == 1) ...[
            Text(
              'What is your main goal?',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 12),
            ..._goals.map(
              (goal) => RadioListTile<String>(
                title: Text(goal.label),
                value: goal.code,
                groupValue: _goal,
                onChanged: (value) => setState(() => _goal = value),
              ),
            ),
          ],
          if (_step == 2) ...[
            Text(
              'What is your current English level?',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 12),
            ..._levels.map(
              (level) => RadioListTile<String>(
                title: Text(level.$2),
                value: level.$1,
                groupValue: _level,
                onChanged: (value) => setState(() => _level = value),
              ),
            ),
          ],
          if (_step == 3) ...[
            Text(
              'How many minutes can you practise each day?',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 12),
            ...[5, 10, 15, 20].map(
              (minutes) => RadioListTile<int>(
                title: Text('$minutes minutes'),
                value: minutes,
                groupValue: _minutes,
                onChanged: (value) => setState(() => _minutes = value),
              ),
            ),
          ],
          if (_step == 4) ...[
            Text(
              'Short placement check',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 8),
            const Text(
              'This check gives an estimate only. You can also choose “I am not sure”.',
            ),
            const SizedBox(height: 12),
            ..._questions.map((question) {
              return Padding(
                padding: const EdgeInsets.only(bottom: 16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      question.prompt,
                      style: Theme.of(context).textTheme.titleSmall,
                    ),
                    ...List.generate(question.options.length, (index) {
                      return RadioListTile<int>(
                        title: Text(question.options[index]),
                        value: index,
                        groupValue: _answers[question.id],
                        onChanged: (value) =>
                            setState(() => _answers[question.id] = value!),
                      );
                    }),
                  ],
                ),
              );
            }),
          ],
          if (_error != null)
            Text(
              _error!,
              style: TextStyle(color: Theme.of(context).colorScheme.error),
            ),
          const SizedBox(height: 12),
          if (_step < 4)
            FilledButton(
              onPressed: _canContinue ? () => setState(() => _step += 1) : null,
              child: const Text('Continue'),
            )
          else ...[
            FilledButton(
              onPressed: _busy || _answers.length != _questions.length
                  ? null
                  : () => _saveAndFinish(skipPlacement: false),
              child: Text(_busy ? 'Saving…' : 'See my estimate'),
            ),
            const SizedBox(height: 8),
            OutlinedButton(
              onPressed: _busy
                  ? null
                  : () => _saveAndFinish(skipPlacement: true),
              child: const Text('I am not sure'),
            ),
          ],
          if (_step > 0)
            TextButton(
              onPressed: _busy ? null : () => setState(() => _step -= 1),
              child: const Text('Back'),
            ),
        ],
      ),
    );
  }
}
