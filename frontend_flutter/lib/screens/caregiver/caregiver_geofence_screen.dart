import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../providers/auth_provider.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';

class _RadiusPresetButton extends StatelessWidget {
  final String label;
  final double radius;
  final bool isSelected;
  final VoidCallback onTap;

  const _RadiusPresetButton({
    required this.label,
    required this.radius,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
        decoration: BoxDecoration(
          color: isSelected
              ? AppColors.primary
              : AppColors.primary.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
          border: Border.all(
            color: isSelected ? AppColors.primary : AppColors.primary.withValues(alpha: 0.3),
            width: isSelected ? 2 : 1,
          ),
        ),
        child: Column(
          children: [
            Text(
              label,
              style: TextStyle(
                fontSize: Dimens.fontSizeBody,
                fontWeight: FontWeight.bold,
                color: isSelected ? Colors.white : AppColors.primary,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 4),
            Text(
              '${radius.round()} m',
              style: TextStyle(
                fontSize: Dimens.fontSizeSmall,
                color: isSelected ? Colors.white70 : AppColors.textSecondary,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class CaregiverGeofenceScreen extends ConsumerStatefulWidget {
  final String patientId;

  const CaregiverGeofenceScreen({super.key, required this.patientId});

  @override
  ConsumerState<CaregiverGeofenceScreen> createState() =>
      _CaregiverGeofenceScreenState();
}

class _CaregiverGeofenceScreenState
    extends ConsumerState<CaregiverGeofenceScreen> {
  double _safeRadius = 500;
  double _latitud = 40.4168;
  double _longitud = -3.7038;
  bool _loading = true;
  bool _saving = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadGeofence();
  }

  Future<void> _loadGeofence() async {
    try {
      final client = ref.read(apiClientProvider);
      final response = await client.dio.get('/geofence/${widget.patientId}');
      final data = response.data as Map<String, dynamic>;
      if (mounted) {
        setState(() {
          _safeRadius = (data['safe_radius'] as num?)?.toDouble() ?? 500;
          _latitud = (data['latitude'] as num?)?.toDouble() ?? 40.4168;
          _longitud = (data['longitude'] as num?)?.toDouble() ?? -3.7038;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  Future<void> _saveGeofence() async {
    setState(() {
      _saving = true;
      _error = null;
    });
    try {
      final client = ref.read(apiClientProvider);
      await client.dio.post(
        '/geofence/${widget.patientId}',
        data: {
          'safe_radius': _safeRadius.round(),
          'latitude': _latitud,
          'longitude': _longitud,
        },
      );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text('Geocerca actualizada correctamente'),
            backgroundColor: AppColors.okGreen,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } on DioException catch (e) {
      final msg = e.response?.data?['detail']?.toString() ??
          'Error de conexion. Revisa tu conexion a internet.';
      if (mounted) {
        setState(() => _error = msg);
      }
    } catch (_) {
      if (mounted) {
        setState(
            () => _error = 'Error inesperado. Intenta de nuevo mas tarde.');
      }
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.backgroundLight,
      appBar: AppBar(
        title: Text('Geocerca — ${widget.patientId}'),
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : Padding(
              padding: const EdgeInsets.all(Dimens.paddingScreen),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(Dimens.paddingCard),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Configuracion de geocerca',
                            style:
                                Theme.of(context).textTheme.titleLarge,
                          ),
                          const SizedBox(height: 16),
                          Row(
                            children: [
                              const Icon(Icons.location_on,
                                  color: AppColors.primary),
                              const SizedBox(width: 8),
                              Text(
                                'Coordenadas del paciente:',
                                style:
                                    Theme.of(context).textTheme.bodyLarge,
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Text(
                            'Latitud: ${_latitud.toStringAsFixed(6)}',
                            style:
                                Theme.of(context).textTheme.bodyMedium,
                          ),
                          Text(
                            'Longitud: ${_longitud.toStringAsFixed(6)}',
                            style:
                                Theme.of(context).textTheme.bodyMedium,
                          ),
                          const SizedBox(height: 16),
                          Row(
                            children: [
                              const Icon(Icons.radar,
                                  color: AppColors.primary),
                              const SizedBox(width: 8),
                              Text(
                                'Radio seguro: ${_safeRadius.round()} m',
                                style:
                                    Theme.of(context).textTheme.bodyLarge,
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Slider(
                            value: _safeRadius,
                            min: 100,
                            max: 2000,
                            divisions: 19,
                            label: '${_safeRadius.round()} m',
                            onChanged: (v) =>
                                setState(() => _safeRadius = v),
                          ),
                          Row(
                            mainAxisAlignment:
                                MainAxisAlignment.spaceBetween,
                            children: const [
                              Text('100 m', style: TextStyle(fontSize: Dimens.fontSizeSmall)),
                              Text('2000 m', style: TextStyle(fontSize: Dimens.fontSizeSmall)),
                            ],
                          ),
                          const SizedBox(height: 12),
                          Row(
                            children: [
                              Expanded(
                                child: _RadiusPresetButton(
                                  label: 'Casa',
                                  radius: 100,
                                  isSelected: _safeRadius == 100,
                                  onTap: () => setState(() => _safeRadius = 100),
                                ),
                              ),
                              const SizedBox(width: 8),
                              Expanded(
                                child: _RadiusPresetButton(
                                  label: 'Barrio',
                                  radius: 500,
                                  isSelected: _safeRadius == 500,
                                  onTap: () => setState(() => _safeRadius = 500),
                                ),
                              ),
                              const SizedBox(width: 8),
                              Expanded(
                                child: _RadiusPresetButton(
                                  label: 'Ciudad',
                                  radius: 2000,
                                  isSelected: _safeRadius == 2000,
                                  onTap: () => setState(() => _safeRadius = 2000),
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 16),
                          Container(
                            width: double.infinity,
                            padding: const EdgeInsets.all(
                                DesignSystem.spaceMD),
                            decoration: BoxDecoration(
                              color: AppColors.primary
                                  .withValues(alpha: 0.08),
                              borderRadius: BorderRadius.circular(
                                  Dimens.borderRadiusCard),
                            ),
                            child: Column(
                              children: [
                                Icon(Icons.info_outline,
                                    color: AppColors.primary, size: 32),
                                const SizedBox(height: 8),
                                Text(
                                  'Cuando el paciente salga del radio seguro se generara una alerta.',
                                  textAlign: TextAlign.center,
                                  style: Theme.of(context)
                                      .textTheme
                                      .bodyMedium,
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  if (_error != null)
                    Padding(
                      padding:
                          const EdgeInsets.only(top: DesignSystem.spaceSM),
                      child: Text(
                        _error!,
                        style: const TextStyle(
                          color: AppColors.sosRed,
                          fontSize: Dimens.fontSizeSmall,
                        ),
                        textAlign: TextAlign.center,
                      ),
                    ),
                  const SizedBox(height: 24),
                  SizedBox(
                    width: double.infinity,
                    height: Dimens.buttonHeight,
                    child: ElevatedButton(
                      onPressed: _saving ? null : _saveGeofence,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.primary,
                        foregroundColor: Colors.white,
                      ),
                      child: _saving
                          ? const SizedBox(
                              width: 24,
                              height: 24,
                              child: CircularProgressIndicator(
                                color: Colors.white,
                                strokeWidth: 2,
                              ),
                            )
                          : const Text('Guardar configuracion'),
                    ),
                  ),
                ],
              ),
            ),
    );
  }
}
