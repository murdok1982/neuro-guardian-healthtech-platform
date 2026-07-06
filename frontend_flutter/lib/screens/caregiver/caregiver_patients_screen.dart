import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import '../../router/route_names.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../widgets/common/undo_snackbar.dart';

class CaregiverPatientsScreen extends StatelessWidget {
  const CaregiverPatientsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.backgroundLight,
      appBar: AppBar(
        title: const Text('Mis pacientes'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(Dimens.paddingScreen),
        children: [
          _PatientCard(
            patientId: 'placeholder-id-1',
            name: 'María García',
            status: 'OK',
            statusColor: AppColors.okGreen,
            lastLocation: 'Calle Mayor 23, Madrid',
            lastUpdate: 'Hace 2 min',
            onRemove: () => _removePatient(context, 'María García'),
          ),
          const SizedBox(height: 12),
          _PatientCard(
            patientId: 'placeholder-id-2',
            name: 'Antonio López',
            status: 'OK',
            statusColor: AppColors.okGreen,
            lastLocation: 'Av. Constitución 45, Madrid',
            lastUpdate: 'Hace 5 min',
            onRemove: () => _removePatient(context, 'Antonio López'),
          ),
        ],
      ),
    );
  }

  void _removePatient(BuildContext context, String name) async {
    final confirmed = await UndoSnackbar.confirmWithUndo(
      context: context,
      title: 'Desvincular paciente',
      message: '¿Estás seguro de desvincular a $name?',
      actionLabel: 'Desvincular',
    );
    if (confirmed && context.mounted) {
      HapticFeedback.heavyImpact();
      UndoSnackbar.show(
        context: context,
        message: '$name desvinculado',
        onUndo: () {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text('$name restaurado'),
              backgroundColor: AppColors.okGreen,
            ),
          );
        },
      );
    }
  }
}

class _PatientCard extends StatelessWidget {
  final String patientId;
  final String name;
  final String status;
  final Color statusColor;
  final String lastLocation;
  final String lastUpdate;
  final VoidCallback? onRemove;

  const _PatientCard({
    required this.patientId,
    required this.name,
    required this.status,
    required this.statusColor,
    required this.lastLocation,
    required this.lastUpdate,
    this.onRemove,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(Dimens.paddingCard),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    color: AppColors.primaryLight.withValues(alpha: 0.2),
                    borderRadius: BorderRadius.circular(24),
                  ),
                  child: const Icon(
                    Icons.person,
                    color: AppColors.primary,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        name,
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'Última actualización: $lastUpdate',
                        style: Theme.of(context).textTheme.bodyMedium,
                      ),
                    ],
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 12,
                    vertical: 6,
                  ),
                  decoration: BoxDecoration(
                    color: statusColor.withValues(alpha: 0.15),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    status,
                    style: TextStyle(
                      color: statusColor,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                const Icon(
                  Icons.location_on,
                  size: 18,
                  color: AppColors.textSecondary,
                ),
                const SizedBox(width: 4),
                Expanded(
                  child: Text(
                    lastLocation,
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                if (onRemove != null)
                  TextButton.icon(
                    onPressed: onRemove,
                    icon: const Icon(Icons.person_remove, color: AppColors.sosRed),
                    label: const Text('Desvincular', style: TextStyle(color: AppColors.sosRed)),
                  ),
                const SizedBox(width: 12),
                OutlinedButton.icon(
                  onPressed: () {},
                  icon: const Icon(Icons.phone),
                  label: const Text('Llamar'),
                ),
                const SizedBox(width: 12),
                ElevatedButton.icon(
                  onPressed: () => context.push(
                    '${RouteNames.caregiverGeofence}/${patientId}',
                  ),
                  icon: const Icon(Icons.map),
                  label: const Text('Geocerca'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
