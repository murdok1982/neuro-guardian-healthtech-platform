import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'auth_provider.dart';

class CaregiverDashboardPatient {
  final String id;
  final String name;
  final String status;
  final String lastLocation;
  final String lastUpdate;

  const CaregiverDashboardPatient({
    required this.id,
    required this.name,
    required this.status,
    required this.lastLocation,
    required this.lastUpdate,
  });

  factory CaregiverDashboardPatient.fromJson(Map<String, dynamic> json) {
    return CaregiverDashboardPatient(
      id: json['id'] as String,
      name: json['user']?['full_name'] as String? ?? 'Paciente',
      status: json['last_known_status'] as String? ?? 'OK',
      lastLocation: json['address'] as String? ?? 'Sin ubicación',
      lastUpdate: 'Reciente',
    );
  }
}

class CaregiverDashboardState {
  final int activePatients;
  final int alerts;
  final String lastActivity;
  final List<CaregiverDashboardPatient> patients;

  const CaregiverDashboardState({
    required this.activePatients,
    required this.alerts,
    required this.lastActivity,
    required this.patients,
  });
}

class CaregiverDashboardNotifier extends AsyncNotifier<CaregiverDashboardState> {
  @override
  Future<CaregiverDashboardState> build() async {
    final authState = ref.read(authProvider);
    if (authState.status != AuthStatus.authenticated || authState.user?.isCaregiver != true) {
      return const CaregiverDashboardState(
        activePatients: 0,
        alerts: 0,
        lastActivity: 'Sin datos',
        patients: [],
      );
    }

    try {
      final client = ref.read(apiClientProvider);
      final response = await client.dio.get('/caregiver/${authState.user!.id}/dashboard');
      final data = response.data as Map<String, dynamic>;
      final patients = (data['patients'] as List<dynamic>? ?? [])
          .map((item) => CaregiverDashboardPatient.fromJson(item as Map<String, dynamic>))
          .toList();

      return CaregiverDashboardState(
        activePatients: patients.length,
        alerts: data['active_alerts'] as int? ?? 0,
        lastActivity: 'Última actualización reciente',
        patients: patients,
      );
    } on DioException catch (_) {
      return const CaregiverDashboardState(
        activePatients: 0,
        alerts: 0,
        lastActivity: 'Sin datos',
        patients: [],
      );
    }
  }
}

final caregiverDashboardProvider = AsyncNotifierProvider<CaregiverDashboardNotifier, CaregiverDashboardState>(
  CaregiverDashboardNotifier.new,
);
