import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'auth_provider.dart';

class PatientSummary {
  final String patientId;
  final String caregiverId;
  final String lastKnownStatus;
  final int activeMedicationsCount;
  final String? nextMedicationName;
  final String? nextMedicationTime;

  const PatientSummary({
    required this.patientId,
    required this.caregiverId,
    required this.lastKnownStatus,
    required this.activeMedicationsCount,
    required this.nextMedicationName,
    required this.nextMedicationTime,
  });

  factory PatientSummary.fromJson(Map<String, dynamic> json) {
    return PatientSummary(
      patientId: json['patient_id'] as String,
      caregiverId: json['caregiver_id'] as String,
      lastKnownStatus: json['last_known_status'] as String? ?? 'OK',
      activeMedicationsCount: json['active_medications_count'] as int? ?? 0,
      nextMedicationName: json['next_medication_name'] as String?,
      nextMedicationTime: json['next_medication_time'] as String?,
    );
  }
}

class PatientSummaryNotifier extends AsyncNotifier<PatientSummary?> {
  @override
  Future<PatientSummary?> build() async {
    final authState = ref.read(authProvider);
    if (authState.status != AuthStatus.authenticated || authState.user?.isCaregiver == true) {
      return null;
    }

    try {
      final client = ref.read(apiClientProvider);
      final response = await client.dio.get('/patient/me/summary');
      return PatientSummary.fromJson(response.data as Map<String, dynamic>);
    } on DioException catch (_) {
      return null;
    }
  }

  Future<void> refresh() async {
    state = const AsyncValue.loading();
    state = await AsyncValue.guard(() async => build());
  }
}

final patientSummaryProvider = AsyncNotifierProvider<PatientSummaryNotifier, PatientSummary?>(
  PatientSummaryNotifier.new,
);
