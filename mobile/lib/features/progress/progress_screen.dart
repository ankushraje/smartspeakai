import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/core/widgets/status_views.dart';

class ProgressScreen extends ConsumerWidget {
  const ProgressScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final profile = ref.watch(sessionProvider).profile;
    return Scaffold(
      appBar: AppBar(title: const Text('Progress')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const MockBanner(
            message: 'Progress history is not tracked in Phase 1. Nothing on this screen is an invented score.',
          ),
          if (profile == null)
            const EmptyView(message: 'Sign in to see your profile level.')
          else ...[
            Text(
              'Selected level: ${profile.englishLevel?.replaceAll('_', ' ') ?? 'Not set'}',
            ),
            Text('Daily goal: ${profile.dailyGoalMinutes ?? '—'} minutes'),
            Text(
              profile.placementEstimatedLevel == null
                  ? 'Placement: ${profile.placementStatus ?? 'not started'}. No estimate is stored.'
                  : 'Placement estimate: ${profile.placementEstimatedLevel!.replaceAll('_', ' ')}. This is an estimate, not a certified score.',
            ),
            const SizedBox(height: 12),
            const Text(
              'Lesson accuracy, streaks, and weekly activity will appear after those features are built.',
            ),
          ],
        ],
      ),
    );
  }
}
