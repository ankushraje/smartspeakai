import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:speaksmart_ai/core/network/api_client.dart';
import 'package:speaksmart_ai/data/models/models.dart';
import 'package:speaksmart_ai/data/repositories/session_store.dart';
import 'package:speaksmart_ai/data/repositories/speaksmart_repository.dart';

final sessionStoreProvider = Provider<SessionStore>((ref) => SessionStore());

final sessionProvider = NotifierProvider<SessionController, SessionState>(
  SessionController.new,
);

class SessionState {
  const SessionState({
    this.ready = false,
    this.token,
    this.profile,
    this.error,
  });

  final bool ready;
  final String? token;
  final UserProfile? profile;
  final String? error;

  bool get isSignedIn => token != null && token!.isNotEmpty;
  bool get needsOnboarding =>
      isSignedIn && !(profile?.onboardingCompleted ?? false);
}

class SessionController extends Notifier<SessionState> {
  @override
  SessionState build() => const SessionState();

  SessionStore get _store => ref.read(sessionStoreProvider);
  SpeakSmartRepository get _repo => ref.read(repositoryProvider);

  Future<void> restore() async {
    try {
      final token = await _store.readToken();
      if (token == null || token.isEmpty) {
        state = const SessionState(ready: true);
        return;
      }
      state = SessionState(ready: false, token: token);
      final profile = await _repo.me();
      state = SessionState(ready: true, token: token, profile: profile);
    } catch (error) {
      await _store.clear();
      state = SessionState(ready: true, error: error.toString());
    }
  }

  Future<void> signup(String email, String password, String name) async {
    final token = await _repo.signup(
      email: email,
      password: password,
      displayName: name,
    );
    await _accept(token);
  }

  Future<void> login(String email, String password) async {
    final token = await _repo.login(email: email, password: password);
    await _accept(token);
  }

  Future<void> refreshProfile() async {
    if (!state.isSignedIn) return;
    final profile = await _repo.me();
    state = SessionState(ready: true, token: state.token, profile: profile);
  }

  Future<void> logout() async {
    try {
      if (state.isSignedIn) {
        await _repo.logout();
      }
    } catch (_) {
      // Local sign-out still proceeds if the server is unavailable.
    }
    await _store.clear();
    state = const SessionState(ready: true);
  }

  Future<void> _accept(String token) async {
    await _store.writeToken(token);
    state = SessionState(ready: false, token: token);
    final profile = await _repo.me();
    state = SessionState(ready: true, token: token, profile: profile);
  }
}

final apiClientProvider = Provider<ApiClient>((ref) {
  return ApiClient(tokenReader: () => ref.read(sessionProvider).token);
});

final repositoryProvider = Provider<SpeakSmartRepository>((ref) {
  return SpeakSmartRepository(ref.watch(apiClientProvider));
});
