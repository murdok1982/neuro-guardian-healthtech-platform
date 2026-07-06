import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'auth_provider.dart';

class MedicationItem {
  final String id;
  final String name;
  final String dosage;
  final String scheduleTime;
  final bool isDue;
  final bool isConfirmed;

  const MedicationItem({
    required this.id,
    required this.name,
    required this.dosage,
    required this.scheduleTime,
    required this.isDue,
    required this.isConfirmed,
  });

  factory MedicationItem.fromJson(Map<String, dynamic> json) {
    return MedicationItem(
      id: json['id'] as String,
      name: json['name'] as String,
      dosage: json['dosage'] as String? ?? '',
      scheduleTime: json['schedule_time'] as String? ?? '',
      isDue: json['is_due'] as bool? ?? false,
      isConfirmed: json['is_confirmed'] as bool? ?? false,
    );
  }
}

class MedicationNotifier extends AsyncNotifier<List<MedicationItem>> {
  @override
  Future<List<MedicationItem>> build() async {
    final authState = ref.read(authProvider);
    if (authState.status != AuthStatus.authenticated || authState.user?.isCaregiver == true) {
      return [];
    }

    try {
      final client = ref.read(apiClientProvider);
      final response = await client.dio.get('/medications/schedule/today');
      final data = response.data as List<dynamic>;
      return data.map((item) => MedicationItem.fromJson(item as Map<String, dynamic>)).toList();
    } on DioException catch (_) {
      return [];
    }
  }

  Future<void> confirmMedication(String medicationId) async {
    try {
      final client = ref.read(apiClientProvider);
      await client.dio.post('/medications/$medicationId/confirm');
      final current = state.valueOrNull ?? [];
      final updated = current
          .map((item) => item.id == medicationId ? MedicationItem(
                id: item.id,
                name: item.name,
                dosage: item.dosage,
                scheduleTime: item.scheduleTime,
                isDue: false,
                isConfirmed: true,
              ) : item)
          .toList();
      state = AsyncValue.data(updated);
    } on DioException catch (_) {
      final current = state.valueOrNull ?? [];
      state = AsyncValue.data(current);
    }
  }
}

final medicationProvider = AsyncNotifierProvider<MedicationNotifier, List<MedicationItem>>(
  MedicationNotifier.new,
);
