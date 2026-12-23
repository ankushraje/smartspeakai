import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:speaksmart_ai/app.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/data/repositories/session_store.dart';

class _MemoryStore extends SessionStore {
  String? token;

  @override
  Future<String?> readToken() async => token;

  @override
  Future<void> writeToken(String value) async => token = value;

  @override
  Future<void> clear() async => token = null;
}

void main() {
  testWidgets('welcome screen offers sign up and log in', (tester) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: [sessionStoreProvider.overrideWithValue(_MemoryStore())],
        child: const SpeakSmartApp(),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('SpeakSmart AI'), findsOneWidget);
    expect(find.text('Create an account'), findsOneWidget);
    expect(find.text('Log in'), findsOneWidget);
  });
}
