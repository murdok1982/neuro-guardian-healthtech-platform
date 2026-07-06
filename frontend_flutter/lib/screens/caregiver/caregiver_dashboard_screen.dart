import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../providers/auth_provider.dart';
import '../../providers/caregiver_dashboard_provider.dart';
import '../../providers/settings_provider.dart';
import '../../router/route_names.dart';
import '../../services/offline_service.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';
import '../../widgets/caregiver/patient_location_map.dart';
import '../../widgets/caregiver/patient_card.dart';
import '../../widgets/caregiver/stats_row.dart';
import '../../widgets/caregiver/timeline_widget.dart';
import '../../widgets/caregiver/expandable_fab.dart';
import '../../widgets/common/empty_state.dart';
import '../../widgets/common/skeleton_loader.dart';
import '../../widgets/common/glass_card.dart';
import 'settings_sheet.dart';

class CaregiverDashboardScreen extends ConsumerWidget {
  const CaregiverDashboardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final authState = ref.watch(authProvider);
    final user = authState.user;
    final dashboardAsync = ref.watch(caregiverDashboardProvider);
    final connectivity = ref.watch(connectivityStatusProvider);
    final settings = ref.watch(settingsProvider);

    final isOffline = connectivity.valueOrNull == ConnectivityStatus.offline;

    return Scaffold(
      backgroundColor: AppColors.backgroundLight,
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('NeuroGuardian AI'),
            if (isOffline)
              const Row(
                children: [
                  Icon(Icons.cloud_off, size: 18, color: Colors.orange),
                  SizedBox(width: 6),
                  Text(
                    'MODO OFFLINE',
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      color: Colors.orange,
                    ),
                  ),
                ],
              ),
          ],
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: () => _showSettingsDrawer(context, ref, settings),
          ),
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () async {
              await ref.read(authProvider.notifier).logout();
              if (context.mounted) {
                context.go(RouteNames.roleSelection);
              }
            },
          ),
        ],
      ),
      drawer: _buildDrawer(context, ref),
      body: RefreshIndicator(
        onRefresh: () async {
          ref.invalidate(caregiverDashboardProvider);
          await ref.read(caregiverDashboardProvider.future);
        },
        child: SingleChildScrollView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(Dimens.paddingScreen),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Bienvenido, ${user?.fullName ?? 'Cuidador'}',
                style: Theme.of(context).textTheme.displayLarge,
              ),
              const SizedBox(height: DesignSystem.spaceLG),
              dashboardAsync.when(
                data: (dashboardState) => AnimatedStatsRow(
                  activePatients: dashboardState.activePatients,
                  alerts: dashboardState.alerts,
                ),
                loading: () => const AnimatedStatsRowSkeleton(),
                error: (_, _) => const SizedBox.shrink(),
              ),
              const SizedBox(height: DesignSystem.spaceLG),
              Text(
                'Tus pacientes',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: DesignSystem.spaceSM),
              dashboardAsync.when(
                data: (dashboardState) {
                  if (dashboardState.patients.isEmpty) {
                    return const EmptyState(
                      icon: Icons.people_outline,
                      title: 'Aún no hay pacientes vinculados',
                      subtitle: 'Añade un paciente para empezar a vigilar su estado.',
                      actionLabel: 'Añadir paciente',
                      onAction: null,
                    );
                  }

                  return Column(
                    children: [
                      ...dashboardState.patients.map((patient) => Padding(
                        padding: const EdgeInsets.only(bottom: DesignSystem.spaceSM),
                        child: PatientStatusCard(
                          name: patient.name,
                          status: patient.status,
                          statusColor: patient.status == 'SOS'
                              ? AppColors.sosRed
                              : AppColors.okGreen,
                          lastLocation: patient.lastLocation,
                          lastUpdate: patient.lastUpdate,
                          onCall: () {},
                          onGeofence: () => context.push(
                            '${RouteNames.caregiverGeofence}/${patient.id}',
                          ),
                        ),
                      )),
                      const SizedBox(height: DesignSystem.spaceSM),
                      GlassCard(
                        variant: GlassVariant.light,
                        child: PatientLocationMap(
                          patientName: dashboardState.patients.isNotEmpty
                              ? dashboardState.patients.first.name
                              : 'Paciente',
                          latitude: 40.4168,
                          longitude: -3.7038,
                          lastUpdate: 'Hace 2 min',
                        ),
                      ),
                      const SizedBox(height: DesignSystem.spaceMD),
                      GlassCard(
                        variant: GlassVariant.light,
                        child: ActivityTimeline(
                          activities: [dashboardState.lastActivity],
                        ),
                      ),
                    ],
                  );
                },
                loading: () => const SkeletonCardLoader(itemCount: 2),
                error: (_, _) => const EmptyState(
                  icon: Icons.error_outline,
                  title: 'No se pudo cargar la vista',
                  subtitle: 'Intenta de nuevo tirando hacia abajo.',
                ),
              ),
            ],
          ),
        ),
      ),
      floatingActionButton: ExpandableFab(
        onAddPatient: () => context.push(RouteNames.caregiverPatients),
        onGeofence: () {},
        onCall: () {},
        onSos: () => _showSosConfirmation(context),
      ),
    );
  }

  Widget _buildDrawer(BuildContext context, WidgetRef ref) {
    return Drawer(
      child: ListView(
        padding: EdgeInsets.zero,
        children: [
          const DrawerHeader(
            decoration: BoxDecoration(color: AppColors.primary),
            child: Text(
              'NeuroGuardian AI',
              style: TextStyle(
                color: Colors.white,
                fontSize: 24,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
          ListTile(
            leading: const Icon(Icons.dashboard),
            title: const Text('Dashboard'),
            onTap: () => Navigator.pop(context),
          ),
          ListTile(
            leading: const Icon(Icons.people),
            title: const Text('Pacientes'),
            onTap: () {
              Navigator.pop(context);
              context.push(RouteNames.caregiverPatients);
            },
          ),
          ListTile(
            leading: const Icon(Icons.map),
            title: const Text('Geocercas'),
            onTap: () {
              Navigator.pop(context);
            },
          ),
          const Divider(),
          ListTile(
            leading: const Icon(Icons.settings),
            title: const Text('Ajustes'),
            onTap: () {
              Navigator.pop(context);
              _showSettingsSheet(context, ref);
            },
          ),
        ],
      ),
    );
  }

  void _showSettingsSheet(BuildContext context, WidgetRef ref) {
    showModalBottomSheet(
      context: context,
      builder: (ctx) => SettingsSheet(ref: ref),
    );
  }

  void _showSettingsDrawer(BuildContext context, WidgetRef ref, SettingsState settings) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Ajustes'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('Tamaño de texto'),
              Slider(
                value: settings.fontSizeScale,
                min: 1.0,
                max: 2.0,
                divisions: 3,
                label: '${settings.fontSizeScale}x',
                onChanged: (v) => ref.read(settingsProvider.notifier).setFontSizeScale(v),
              ),
              const SizedBox(height: 16),
              const Text('Modo alto contraste'),
              SwitchListTile(
                title: const Text('Alto contraste'),
                value: settings.themeOption == ThemeOption.highContrast,
                onChanged: (v) => ref.read(settingsProvider.notifier).setThemeOption(
                  v ? ThemeOption.highContrast : ThemeOption.system,
                ),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cerrar')),
        ],
      ),
    );
  }

  static void _showSosConfirmation(BuildContext context) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Row(
          children: [
            Icon(Icons.warning, color: AppColors.sosRed, size: 28),
            SizedBox(width: 12),
            Text('Emergencia'),
          ],
        ),
        content: const Text(
          '¿Quieres enviar una alerta a TODOS tus pacientes?',
          style: TextStyle(fontSize: Dimens.fontSizeBody),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Cancelar', style: TextStyle(fontSize: 16)),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.pop(ctx);
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(
                  content: Text('Alerta de emergencia enviada a todos los pacientes'),
                  backgroundColor: AppColors.sosRed,
                  behavior: SnackBarBehavior.floating,
                ),
              );
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.sosRed,
              foregroundColor: Colors.white,
            ),
            child: const Text('Enviar alerta'),
          ),
        ],
      ),
    );
  }
}
