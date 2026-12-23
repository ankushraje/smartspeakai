import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/features/auth/auth_screens.dart';
import 'package:speaksmart_ai/features/home/home_shell.dart';
import 'package:speaksmart_ai/features/learn/learn_screens.dart';
import 'package:speaksmart_ai/features/onboarding/onboarding_screen.dart';
import 'package:speaksmart_ai/features/profile/profile_screens.dart';
import 'package:speaksmart_ai/features/progress/progress_screen.dart';
import 'package:speaksmart_ai/features/speak/speak_screen.dart';

final appRouterProvider = Provider<GoRouter>((ref) {
  final session = ref.watch(sessionProvider);
  return GoRouter(
    initialLocation: '/welcome',
    redirect: (context, state) {
      if (!session.ready) return '/splash';
      final path = state.uri.path;
      final public =
          path == '/welcome' ||
          path == '/login' ||
          path == '/signup' ||
          path == '/forgot' ||
          path == '/splash';
      if (!session.isSignedIn && !public) return '/welcome';
      if (session.isSignedIn &&
          session.needsOnboarding &&
          path != '/onboarding')
        return '/onboarding';
      if (session.isSignedIn &&
          !session.needsOnboarding &&
          (public || path == '/onboarding'))
        return '/home';
      return null;
    },
    routes: [
      GoRoute(
        path: '/splash',
        builder: (context, state) => const SplashScreen(),
      ),
      GoRoute(
        path: '/welcome',
        builder: (context, state) => const WelcomeScreen(),
      ),
      GoRoute(path: '/login', builder: (context, state) => const LoginScreen()),
      GoRoute(
        path: '/signup',
        builder: (context, state) => const SignupScreen(),
      ),
      GoRoute(
        path: '/forgot',
        builder: (context, state) => const ForgotPasswordScreen(),
      ),
      GoRoute(
        path: '/onboarding',
        builder: (context, state) => const OnboardingScreen(),
      ),
      StatefulShellRoute.indexedStack(
        builder: (context, state, navigationShell) =>
            HomeShell(navigationShell: navigationShell),
        branches: [
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/home',
                builder: (context, state) => const DashboardScreen(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/learn',
                builder: (context, state) => const LearnScreen(),
                routes: [
                  GoRoute(
                    path: 'lessons/:id',
                    builder: (context, state) =>
                        LessonScreen(lessonId: state.pathParameters['id']!),
                  ),
                ],
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/speak',
                builder: (context, state) => const SpeakScreen(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/progress',
                builder: (context, state) => const ProgressScreen(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/profile',
                builder: (context, state) => const ProfileScreen(),
                routes: [
                  GoRoute(
                    path: 'edit',
                    builder: (context, state) => const EditProfileScreen(),
                  ),
                ],
              ),
            ],
          ),
        ],
      ),
    ],
  );
});
