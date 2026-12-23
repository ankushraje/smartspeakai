import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/core/widgets/status_views.dart';
import 'package:speaksmart_ai/data/models/models.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  late Future<List<PlanOption>> _plans;

  @override
  void initState() {
    super.initState();
    _plans = ref.read(repositoryProvider).plans();
  }

  @override
  Widget build(BuildContext context) {
    final profile = ref.watch(sessionProvider).profile;
    return Scaffold(
      appBar: AppBar(title: const Text('Profile')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (profile?.mockLabel != null)
            MockBanner(message: profile!.mockLabel!),
          if (profile == null)
            const EmptyView(message: 'Profile is unavailable.')
          else ...[
            Text(
              profile.displayName,
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            Text(profile.email),
            Text(
              profile.emailVerified
                  ? 'Email marked verified for local mock use.'
                  : 'Email is not verified. Firebase verification is not configured.',
            ),
            const SizedBox(height: 8),
            Text('Language: ${_languageLabel(profile.nativeLanguageCode)}'),
            Text('Goal: ${_goalLabel(profile.learningGoal)}'),
            Text('Level: ${_levelLabel(profile.englishLevel)}'),
            Text('Daily goal: ${profile.dailyGoalMinutes ?? '—'} minutes'),
            const SizedBox(height: 12),
            FilledButton(
              onPressed: () => context.go('/profile/edit'),
              child: const Text('Edit learning choices'),
            ),
            const SizedBox(height: 8),
            OutlinedButton(
              onPressed: () => ref.read(sessionProvider.notifier).logout(),
              child: const Text('Log out'),
            ),
            const SizedBox(height: 8),
            TextButton(
              onPressed: () async {
                final message = await ref
                    .read(repositoryProvider)
                    .requestDeletion();
                await ref.read(sessionProvider.notifier).logout();
                if (context.mounted) {
                  ScaffoldMessenger.of(context)
                      .showSnackBar(SnackBar(content: Text(message)));
                }
              },
              child: const Text('Request account deletion'),
            ),
          ],
          const SizedBox(height: 16),
          Text('Plans', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          FutureBuilder<List<PlanOption>>(
            future: _plans,
            builder: (context, snapshot) {
              if (snapshot.connectionState != ConnectionState.done)
                return const LoadingView(label: 'Loading plans');
              if (snapshot.hasError) {
                return ErrorView(
                  message: snapshot.error.toString(),
                  onRetry: () => setState(
                    () => _plans = ref.read(repositoryProvider).plans(),
                  ),
                );
              }
              final plans = snapshot.data ?? [];
              if (plans.isEmpty)
                return const EmptyView(message: 'No plans are published.');
              return Column(
                children: plans
                    .map(
                      (plan) => Card(
                        child: ListTile(
                          title: Text(
                            '${plan.name} · ₹${plan.illustrativePriceInr}',
                          ),
                          subtitle: Text(
                            '${plan.durationLabel}\n${plan.pricingNote}',
                          ),
                          isThreeLine: true,
                        ),
                      ),
                    )
                    .toList(),
              );
            },
          ),
          const SizedBox(height: 8),
          const MockBanner(
            message: 'Checkout is unavailable. Razorpay and Google Play Billing are not configured, and no payment can succeed.',
          ),
        ],
      ),
    );
  }
}

String _languageLabel(String? code) {
  const labels = {
    'en': 'English',
    'hi': 'Hindi',
    'mr': 'Marathi',
    'gu': 'Gujarati',
    'ta': 'Tamil',
    'te': 'Telugu',
    'bn': 'Bengali',
    'kn': 'Kannada',
    'ml': 'Malayalam',
    'pa': 'Punjabi',
  };
  if (code == null) return 'Not set';
  return labels[code] ?? code;
}

String _goalLabel(String? code) {
  const labels = {
    'daily_conversation': 'Daily conversation',
    'workplace': 'Workplace English',
    'interviews': 'Interviews',
    'studies': 'Studies',
    'travel': 'Travel',
    'confidence': 'Confidence',
    'general': 'General English',
  };
  if (code == null) return 'Not set';
  return labels[code] ?? code;
}

String _levelLabel(String? code) {
  if (code == null) return 'Not set';
  return code.replaceAll('_', ' ');
}

class EditProfileScreen extends ConsumerStatefulWidget {
  const EditProfileScreen({super.key});

  @override
  ConsumerState<EditProfileScreen> createState() => _EditProfileScreenState();
}

class _EditProfileScreenState extends ConsumerState<EditProfileScreen> {
  late final TextEditingController _name;
  String? _language;
  String? _goal;
  String? _level;
  int? _minutes;
  String? _error;
  bool _busy = false;
  List<LanguageOption> _languages = [];
  List<GoalOption> _goals = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    final profile = ref.read(sessionProvider).profile;
    _name = TextEditingController(text: profile?.displayName ?? '');
    _language = profile?.nativeLanguageCode;
    _goal = profile?.learningGoal;
    _level = profile?.englishLevel;
    _minutes = profile?.dailyGoalMinutes;
    _load();
  }

  Future<void> _load() async {
    final repo = ref.read(repositoryProvider);
    final languages = await repo.languages();
    final goals = await repo.goals();
    if (!mounted) return;
    setState(() {
      _languages = languages;
      _goals = goals;
      _loading = false;
    });
  }

  @override
  void dispose() {
    _name.dispose();
    super.dispose();
  }

  Future<void> _save() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await ref.read(repositoryProvider).updateProfile({
        'display_name': _name.text.trim(),
        'native_language_code': _language,
        'learning_goal': _goal,
        'english_level': _level,
        'daily_goal_minutes': _minutes,
      });
      await ref.read(sessionProvider.notifier).refreshProfile();
      if (mounted) context.go('/profile');
    } catch (error) {
      setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Edit profile')),
      body: _loading
          ? const LoadingView(label: 'Loading profile choices')
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                TextField(
                  controller: _name,
                  decoration: const InputDecoration(labelText: 'Name'),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: _language,
                  decoration: const InputDecoration(labelText: 'Language'),
                  items: _languages
                      .map(
                        (item) => DropdownMenuItem(
                          value: item.code,
                          child: Text(item.englishName),
                        ),
                      )
                      .toList(),
                  onChanged: (value) => setState(() => _language = value),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: _goal,
                  decoration: const InputDecoration(labelText: 'Goal'),
                  items: _goals
                      .map(
                        (item) => DropdownMenuItem(
                          value: item.code,
                          child: Text(item.label),
                        ),
                      )
                      .toList(),
                  onChanged: (value) => setState(() => _goal = value),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: _level,
                  decoration: const InputDecoration(labelText: 'Level'),
                  items: const [
                    DropdownMenuItem(
                      value: 'beginner',
                      child: Text('Beginner'),
                    ),
                    DropdownMenuItem(
                      value: 'elementary',
                      child: Text('Elementary'),
                    ),
                    DropdownMenuItem(
                      value: 'intermediate',
                      child: Text('Intermediate'),
                    ),
                    DropdownMenuItem(
                      value: 'upper_intermediate',
                      child: Text('Upper intermediate'),
                    ),
                    DropdownMenuItem(
                      value: 'advanced',
                      child: Text('Advanced'),
                    ),
                  ],
                  onChanged: (value) => setState(() => _level = value),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<int>(
                  initialValue: _minutes,
                  decoration: const InputDecoration(labelText: 'Daily minutes'),
                  items: const [
                    DropdownMenuItem(value: 5, child: Text('5')),
                    DropdownMenuItem(value: 10, child: Text('10')),
                    DropdownMenuItem(value: 15, child: Text('15')),
                    DropdownMenuItem(value: 20, child: Text('20')),
                  ],
                  onChanged: (value) => setState(() => _minutes = value),
                ),
                if (_error != null) ...[
                  const SizedBox(height: 12),
                  Text(_error!),
                ],
                const SizedBox(height: 16),
                FilledButton(
                  onPressed: _busy ? null : _save,
                  child: Text(_busy ? 'Saving…' : 'Save'),
                ),
              ],
            ),
    );
  }
}
