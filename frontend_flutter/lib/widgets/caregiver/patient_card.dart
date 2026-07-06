import 'package:flutter/material.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';

class PatientStatusCard extends StatelessWidget {
  final String name;
  final String status;
  final Color statusColor;
  final String lastLocation;
  final String lastUpdate;
  final VoidCallback onCall;
  final VoidCallback onGeofence;

  const PatientStatusCard({
    super.key,
    required this.name,
    required this.status,
    required this.statusColor,
    required this.lastLocation,
    required this.lastUpdate,
    required this.onCall,
    required this.onGeofence,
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
                  width: 16,
                  height: 16,
                  decoration: BoxDecoration(
                    color: statusColor,
                    shape: BoxShape.circle,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    name,
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                ),
                Text(
                  status,
                  style: TextStyle(
                    color: statusColor,
                    fontWeight: FontWeight.bold,
                    fontSize: Dimens.fontSizeBody,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                const Icon(Icons.location_on, size: 18, color: AppColors.textSecondary),
                const SizedBox(width: 4),
                Expanded(
                  child: Text(
                    lastLocation,
                    style: Theme.of(context).textTheme.bodyMedium,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              'Última actualización: $lastUpdate',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 12),
            Row(
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                TextButton.icon(
                  onPressed: onGeofence,
                  icon: const Icon(Icons.map),
                  label: const Text('Geocerca'),
                ),
                const SizedBox(width: 8),
                TextButton.icon(
                  onPressed: onCall,
                  icon: const Icon(Icons.phone),
                  label: const Text('Llamar'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
