import 'package:flutter/material.dart';

class PatientLocationMap extends StatelessWidget {
  final String patientName;
  final double latitude;
  final double longitude;
  final String? lastUpdate;

  const PatientLocationMap({
    super.key,
    required this.patientName,
    required this.latitude,
    required this.longitude,
    this.lastUpdate,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.map, color: Colors.blue),
                const SizedBox(width: 8),
                Text(
                  'Ubicación de $patientName',
                  style: Theme.of(context).textTheme.titleMedium,
                ),
              ],
            ),
            const SizedBox(height: 12),
            Container(
              width: double.infinity,
              height: 200,
              decoration: BoxDecoration(
                color: Colors.grey.shade200,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.location_on, size: 48, color: Colors.red),
                    const SizedBox(height: 8),
                    Text(
                      'Lat: ${latitude.toStringAsFixed(4)}',
                      style: const TextStyle(fontSize: 16),
                    ),
                    Text(
                      'Lng: ${longitude.toStringAsFixed(4)}',
                      style: const TextStyle(fontSize: 16),
                    ),
                    if (lastUpdate != null) ...[
                      const SizedBox(height: 4),
                      Text(
                        'Última actualización: $lastUpdate',
                        style: const TextStyle(fontSize: 12, color: Colors.grey),
                      ),
                    ],
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
