import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../providers/auth_provider.dart';
import '../screens/auth/login_screen.dart';
import '../screens/auth/register_screen.dart';
import '../screens/caregiver/caregiver_dashboard_screen.dart';
import '../screens/caregiver/caregiver_geofence_screen.dart';
import '../screens/caregiver/caregiver_patients_screen.dart';
import '../screens/patient/patient_home_screen.dart';
import '../screens/patient/patient_medication_screen.dart';
import '../screens/patient/patient_sos_screen.dart';
import '../screens/patient/patient_gallery_screen.dart';
import '../screens/role_selection/role_selection_screen.dart';
import '../screens/settings/settings_screen.dart';
import 'route_names.dart';

final _rootNavigatorKey = GlobalKey<NavigatorState>();

final appRouterProvider = Provider<GoRouter>((ref) {
  final authState = ref.watch(authProvider);

  return GoRouter(
    navigatorKey: _rootNavigatorKey,
    initialLocation: RouteNames.roleSelection,
    debugLogDiagnostics: false,
    redirect: (context, state) {
      final isAuthenticated = authState.status == AuthStatus.authenticated;
      final isAuthRoute = state.matchedLocation == RouteNames.login ||
          state.matchedLocation == RouteNames.register ||
          state.matchedLocation == RouteNames.roleSelection;

      if (!isAuthenticated && !isAuthRoute) {
        return RouteNames.roleSelection;
      }

      if (isAuthenticated && isAuthRoute) {
        final user = authState.user;
        if (user != null) {
          return user.isCaregiver
              ? RouteNames.caregiverDashboard
              : RouteNames.patientHome;
        }
      }

      return null;
    },
    routes: [
      GoRoute(
        path: RouteNames.roleSelection,
        builder: (context, state) => const RoleSelectionScreen(),
      ),
      GoRoute(
        path: RouteNames.login,
        builder: (context, state) => const LoginScreen(),
      ),
      GoRoute(
        path: RouteNames.register,
        builder: (context, state) => RegisterScreen(initialIsCaregiver: state.extra as bool?),
      ),
      GoRoute(
        path: RouteNames.patientHome,
        builder: (context, state) => const PatientHomeScreen(),
      ),
      GoRoute(
        path: RouteNames.patientMedication,
        builder: (context, state) => const PatientMedicationScreen(),
      ),
      GoRoute(
        path: RouteNames.patientSos,
        builder: (context, state) => const PatientSosScreen(),
      ),
      GoRoute(
        path: RouteNames.patientGallery,
        builder: (context, state) => const PatientGalleryScreen(),
      ),
      GoRoute(
        path: RouteNames.caregiverDashboard,
        builder: (context, state) => const CaregiverDashboardScreen(),
      ),
      GoRoute(
        path: RouteNames.caregiverPatients,
        builder: (context, state) => const CaregiverPatientsScreen(),
      ),
      GoRoute(
        path: '${RouteNames.caregiverGeofence}/:patientId',
        builder: (context, state) {
          final patientId = state.pathParameters['patientId'] ?? '';
          return CaregiverGeofenceScreen(patientId: patientId);
        },
      ),
      GoRoute(
        path: RouteNames.settings,
        builder: (context, state) => const SettingsScreen(),
      ),
    ],
  );
});
