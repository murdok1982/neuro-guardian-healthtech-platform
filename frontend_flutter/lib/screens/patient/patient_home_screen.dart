import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../providers/auth_provider.dart';
import '../../providers/patient_summary_provider.dart';
import '../../router/route_names.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';
import '../../theme/animations.dart';
import '../../widgets/common/empty_state.dart';
import '../../widgets/common/secure_wrapper.dart';
import '../../widgets/common/skeleton_loader.dart';
import '../../widgets/common/glass_card.dart';
import '../../widgets/patient/giant_button.dart';

class PatientHomeScreen extends ConsumerStatefulWidget {
  const PatientHomeScreen({super.key});

  @override
  ConsumerState<PatientHomeScreen> createState() => _PatientHomeScreenState();
}

class _PatientHomeScreenState extends ConsumerState<PatientHomeScreen> {
  StreamSubscription<DateTime>? _clockSubscription;

  @override
  void initState() {
    super.initState();
    _clockSubscription = Stream.periodic(
      const Duration(seconds: 1),
      (_) => DateTime.now(),
    ).listen((_) {
      if (mounted) setState(() {});
    });
  }

  @override
  void dispose() {
    _clockSubscription?.cancel();
    super.dispose();
  }

  String _formattedTime() {
    final now = DateTime.now();
    final hour = now.hour.toString().padLeft(2, '0');
    final minute = now.minute.toString().padLeft(2, '0');
    return '$hour:$minute';
  }

  String _dayPeriod() {
    final hour = DateTime.now().hour;
    if (hour < 12) return 'mañana';
    if (hour < 18) return 'tarde';
    return 'noche';
  }

  @override
  Widget build(BuildContext context) {
    final authState = ref.watch(authProvider);
    final user = authState.user;
    final caregiverName = user?.caregiverName ?? 'tu cuidador';
    final summaryAsync = ref.watch(patientSummaryProvider);

    return SecureWrapper(
      child: Scaffold(
        backgroundColor: AppColors.highContrastBg,
        body: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(Dimens.paddingScreen),
            child: Column(
              children: [
                const SizedBox(height: DesignSystem.spaceMD),
                Semantics(
                  label: 'Hora actual',
                  child: Hero(
                    tag: HeroTags.clockDisplay,
                    child: Text(
                      _formattedTime(),
                      style: const TextStyle(
                        fontSize: 48,
                        fontWeight: FontWeight.bold,
                        color: AppColors.highContrastText,
                        letterSpacing: 2,
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceXS),
                Semantics(
                  label: 'Hola, ${user?.fullName ?? 'Paciente'}',
                  child: Text(
                    'Hola, ${user?.fullName ?? 'Paciente'}',
                    style: const TextStyle(
                      fontSize: Dimens.fontSizeTitle,
                      fontWeight: FontWeight.bold,
                      color: AppColors.highContrastText,
                    ),
                    textAlign: TextAlign.center,
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceLG),
                summaryAsync.when(
                  data: (summary) {
                    final statusText = summary?.lastKnownStatus ?? 'OK';
                    final medsCount = summary?.activeMedicationsCount ?? 0;
                    final nextMedication = summary?.nextMedicationName ?? 'Sin medicación pendiente';
                    final nextTime = summary?.nextMedicationTime ?? '--:--';
                    return GlassCard(
                      variant: GlassVariant.dark,
                      child: Semantics(
                        label: 'Resumen del día. Estado: $statusText. Medicaciones activas: $medsCount. Próxima medicación: $nextMedication a las $nextTime',
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Buenos $_dayPeriod',
                              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                                fontWeight: FontWeight.bold,
                                color: AppColors.highContrastText,
                              ),
                            ),
                            const SizedBox(height: DesignSystem.spaceSM),
                            _InfoRow(label: 'Estado', value: statusText),
                            _InfoRow(label: 'Medicaciones', value: '$medsCount activas'),
                            _InfoRow(label: 'Próxima', value: nextMedication),
                            _InfoRow(label: 'Hora', value: nextTime),
                          ],
                        ),
                      ),
                    );
                  },
                  loading: () => const SizedBox(
                    height: 160,
                    child: SkeletonListLoader(itemCount: 4, itemHeight: 24, spacing: 8),
                  ),
                  error: (_, _) => const EmptyState(
                    icon: Icons.cloud_off,
                    title: 'No se pudo cargar el resumen',
                    subtitle: 'Revisa tu conexión e inténtalo de nuevo.',
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceLG),
                Expanded(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      GiantButton(
                        label: 'Medicación',
                        icon: Icons.medication,
                        onPressed: () {
                          HapticFeedback.mediumImpact();
                          context.push(RouteNames.patientMedication);
                        },
                        backgroundColor: AppColors.primaryLight,
                        foregroundColor: Colors.black,
                        height: 90,
                        semanticLabel: 'Botón: Ir a medicación',
                      ),
                      const SizedBox(height: 20),
                      GiantButton(
                        label: 'Llamar a $caregiverName',
                        icon: Icons.phone,
                        onPressed: () {
                          HapticFeedback.mediumImpact();
                          final phone = user?.caregiverPhone;
                          if (phone != null && phone.isNotEmpty) {
                            launchUrl(Uri.parse('tel:$phone'));
                          }
                        },
                        backgroundColor: AppColors.okGreen,
                        foregroundColor: Colors.white,
                        height: 90,
                        semanticLabel: 'Botón: Llamar a $caregiverName',
                      ),
                      const SizedBox(height: 20),
                      GiantButton(
                        label: 'Galería',
                        icon: Icons.photo_library,
                        onPressed: () {
                          HapticFeedback.mediumImpact();
                          context.push(RouteNames.patientGallery);
                        },
                        backgroundColor: AppColors.warningAmber,
                        foregroundColor: Colors.black,
                        height: 90,
                        semanticLabel: 'Botón: Abrir galería',
                      ),
                    ],
                  ),
                ),
                const Spacer(),
                _SosButton(onPressed: () {
                  HapticFeedback.heavyImpact();
                  context.push(RouteNames.patientSos);
                }),
                const SizedBox(height: DesignSystem.spaceXL),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _SosButton extends StatefulWidget {
  final VoidCallback onPressed;

  const _SosButton({required this.onPressed});

  @override
  State<_SosButton> createState() => _SosButtonState();
}

class _SosButtonState extends State<_SosButton>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _animation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: AppAnimations.extraSlow,
    )..repeat(reverse: true);
    _animation = Tween<double>(begin: 1.0, end: 1.08).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'Botón de emergencia SOS. Toque para enviar alerta a su cuidador',
      button: true,
      child: Hero(
        tag: HeroTags.sosButton,
        child: AnimatedBuilder(
          animation: _animation,
          builder: (context, child) {
            return Container(
              width: 140,
              height: 140,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                    color: AppColors.sosRed.withValues(alpha: 0.4 * (_animation.value - 0.9) * 10),
                    blurRadius: 25 * _animation.value,
                    spreadRadius: 5 * (_animation.value - 0.9) * 10,
                  ),
                ],
              ),
              child: Transform.scale(
                scale: _animation.value,
                child: ElevatedButton(
                  onPressed: widget.onPressed,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.sosRed,
                    foregroundColor: Colors.white,
                    shape: const CircleBorder(),
                    elevation: 8,
                    padding: const EdgeInsets.all(20),
                  ),
                  child: const Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(Icons.warning, size: 48),
                      SizedBox(height: 4),
                      Text(
                        'SOS',
                        style: TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final String label;
  final String value;

  const _InfoRow({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        children: [
          Expanded(
            child: Text(label, style: Theme.of(context).textTheme.bodyLarge?.copyWith(
              color: AppColors.highContrastText,
            )),
          ),
          Text(
            value,
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(
              fontWeight: FontWeight.bold,
              color: AppColors.highContrastButton,
            ),
          ),
        ],
      ),
    );
  }
}
