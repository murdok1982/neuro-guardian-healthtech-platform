import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'providers/auth_provider.dart';
import 'providers/settings_provider.dart';
import 'router/app_router.dart';
import 'services/notification_service.dart';
import 'services/offline_service.dart';
import 'theme/app_theme.dart';
import 'theme/color_blind_filters.dart';
import 'theme/dimens.dart';

class NeuroGuardianApp extends ConsumerStatefulWidget {
  const NeuroGuardianApp({super.key});

  @override
  ConsumerState<NeuroGuardianApp> createState() => _NeuroGuardianAppState();
}

class _NeuroGuardianAppState extends ConsumerState<NeuroGuardianApp> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() async {
      await ref.read(settingsProvider.notifier).load();
      NotificationService.instance.setApiClient(ref.read(apiClientProvider));
      ref.read(offlineServiceProvider).initialize();
      ref.read(authProvider.notifier).checkAuth();
    });
  }

  @override
  Widget build(BuildContext context) {
    final router = ref.watch(appRouterProvider);
    final settings = ref.watch(settingsProvider);
    final authState = ref.watch(authProvider);

    Dimens.updateScale(settings.fontSizeScale);

    ThemeMode themeMode;
    switch (settings.themeOption) {
      case ThemeOption.light:
        themeMode = ThemeMode.light;
      case ThemeOption.dark:
        themeMode = ThemeMode.dark;
      case ThemeOption.highContrast:
        themeMode = ThemeMode.dark;
      case ThemeOption.system:
        themeMode = ThemeMode.system;
    }

    final isPatient = authState.status == AuthStatus.authenticated &&
        authState.user != null &&
        !authState.user!.isCaregiver;
    if (isPatient) {
      themeMode = ThemeMode.dark;
    }

    final isHighContrast = settings.themeOption == ThemeOption.highContrast;

    return ColorFiltered(
      colorFilter: settings.colorBlindEnabled && settings.colorBlindMode != 'normal'
          ? (ColorBlindFilters.forMode(settings.colorBlindMode) ?? const ColorFilter.mode(Colors.transparent, BlendMode.dst))
          : const ColorFilter.mode(Colors.transparent, BlendMode.dst),
      child: MaterialApp.router(
        title: 'NeuroGuardian AI',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.lightTheme,
        darkTheme: isHighContrast ? AppTheme.highContrastTheme : AppTheme.darkTheme,
        themeMode: themeMode,
        routerConfig: router,
      ),
    );
  }
}
