import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:speaksmart_ai/core/config/brand.dart';
import 'package:speaksmart_ai/core/router/app_router.dart';
import 'package:speaksmart_ai/core/state/providers.dart';
import 'package:speaksmart_ai/core/theme/app_theme.dart';

class SpeakSmartApp extends ConsumerStatefulWidget {
  const SpeakSmartApp({super.key});

  @override
  ConsumerState<SpeakSmartApp> createState() => _SpeakSmartAppState();
}

class _SpeakSmartAppState extends ConsumerState<SpeakSmartApp> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => ref.read(sessionProvider.notifier).restore());
  }

  @override
  Widget build(BuildContext context) {
    final router = ref.watch(appRouterProvider);
    return MaterialApp.router(
      title: AppBrand.name,
      theme: AppTheme.light(),
      darkTheme: AppTheme.dark(),
      themeMode: ThemeMode.system,
      routerConfig: router,
    );
  }
}
