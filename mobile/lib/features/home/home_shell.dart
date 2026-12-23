import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/core/widgets/status_views.dart';
import 'package:speaksmart_ai/data/models/models.dart';

class HomeShell extends StatelessWidget {
  const HomeShell({super.key, required this.navigationShell});

  final StatefulNavigationShell navigationShell;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: navigationShell,
      bottomNavigationBar: NavigationBar(
        selectedIndex: navigationShell.currentIndex,
        onDestinationSelected: navigationShell.goBranch,
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.menu_book_outlined),
            selectedIcon: Icon(Icons.menu_book),
            label: 'Learn',
          ),
          NavigationDestination(
            icon: Icon(Icons.mic_none),
            selectedIcon: Icon(Icons.mic),
            label: 'Speak',
          ),
          NavigationDestination(
            icon: Icon(Icons.insights_outlined),
            selectedIcon: Icon(Icons.insights),
            label: 'Progress',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outline),
            selectedIcon: Icon(Icons.person),
            label: 'Profile',
          ),
        ],
      ),
    );
  }
}

class DashboardScreen extends ConsumerStatefulWidget {
  const DashboardScreen({super.key});

  @override
  ConsumerState<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends ConsumerState<DashboardScreen> {
  late Future<DashboardData> _future;

  @override
  void initState() {
    super.initState();
    _future = ref.read(repositoryProvider).dashboard();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Home')),
      body: FutureBuilder<DashboardData>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const LoadingView(label: 'Loading your dashboard');
          }
          if (snapshot.hasError) {
            return ErrorView(
              message: snapshot.error.toString(),
              onRetry: () => setState(
                () => _future = ref.read(repositoryProvider).dashboard(),
              ),
            );
          }
          final data = snapshot.data;
          if (data == null)
            return const EmptyView(message: 'No dashboard data yet.');
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              if (data.sampleDataLabel != null)
                MockBanner(message: data.sampleDataLabel!),
              Text(
                'Hello, ${data.greetingName}',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 8),
              Text('Level: ${_label(data.englishLevel)}'),
              Text('Daily goal: ${data.dailyGoalMinutes ?? '—'} minutes'),
              Text(data.streakNote),
              const SizedBox(height: 12),
              MockBanner(message: data.subscriptionLabel),
              if (data.continueLesson != null)
                Card(
                  child: ListTile(
                    title: const Text('Continue learning'),
                    subtitle: Text(data.continueLesson!.title),
                    trailing: const Icon(Icons.chevron_right),
                    onTap: () =>
                        context.go('/learn/lessons/${data.continueLesson!.id}'),
                  ),
                )
              else
                const EmptyView(message: 'No stored lesson is available yet.'),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  ActionChip(
                    label: const Text('Speak with AI'),
                    onPressed: () => context.go('/speak'),
                  ),
                  ActionChip(
                    label: const Text('Lessons'),
                    onPressed: () => context.go('/learn'),
                  ),
                  ActionChip(
                    label: const Text('Progress'),
                    onPressed: () => context.go('/progress'),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              const Text(
                'Grammar, vocabulary, listening, reading, and daily challenges arrive in the next learning phase. Stored lessons are available now.',
              ),
            ],
          );
        },
      ),
    );
  }

  String _label(String? level) {
    if (level == null) return 'Not set';
    return level.replaceAll('_', ' ');
  }
}
