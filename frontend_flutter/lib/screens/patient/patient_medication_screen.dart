import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../providers/medication_provider.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';
import '../../theme/animations.dart';
import '../../widgets/common/empty_state.dart';
import '../../widgets/common/secure_wrapper.dart';
import '../../widgets/common/skeleton_loader.dart';

class PatientMedicationScreen extends ConsumerStatefulWidget {
  const PatientMedicationScreen({super.key});

  @override
  ConsumerState<PatientMedicationScreen> createState() =>
      _PatientMedicationScreenState();
}

class _PatientMedicationScreenState extends ConsumerState<PatientMedicationScreen> {
  String? _confirmedId;

  void _confirmMedication(String medicationId, String name) {
    HapticFeedback.heavyImpact();
    setState(() => _confirmedId = medicationId);
    ref.read(medicationProvider.notifier).confirmMedication(medicationId);
    Future.delayed(AppAnimations.normal, () {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Row(
              children: [
                const Icon(Icons.check_circle, color: Colors.white),
                const SizedBox(width: DesignSystem.spaceXS),
                Text('$name registrada', style: const TextStyle(fontSize: 18)),
              ],
            ),
            duration: const Duration(seconds: 3),
            backgroundColor: AppColors.okGreen,
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(DesignSystem.radiusSM),
            ),
          ),
        );
      }
    });
  }

  Color _medicationColor(String name) {
    final hash = name.hashCode;
    final colors = [
      AppColors.primary,
      AppColors.okGreen,
      AppColors.warningAmber,
      const Color(0xFF7B1FA2),
      const Color(0xFF00897B),
      const Color(0xFFE65100),
    ];
    return colors[hash.abs() % colors.length];
  }

  @override
  Widget build(BuildContext context) {
    final medicationsAsync = ref.watch(medicationProvider);

    return SecureWrapper(
      child: Scaffold(
        backgroundColor: AppColors.highContrastBg,
        appBar: AppBar(
          title: Semantics(
            label: 'Pantalla de medicación',
            child: const Text(
              'Medicación',
              style: TextStyle(color: AppColors.highContrastText),
            ),
          ),
          backgroundColor: AppColors.highContrastBg,
          iconTheme:
              const IconThemeData(color: AppColors.highContrastText),
        ),
        body: Padding(
          padding: const EdgeInsets.all(Dimens.paddingScreen),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const Text(
                    'Tus medicamentos de hoy',
                    style: TextStyle(
                      fontSize: Dimens.fontSizeTitle,
                      fontWeight: FontWeight.bold,
                      color: AppColors.highContrastText,
                    ),
                  ),
                  const Spacer(),
                  Hero(
                    tag: HeroTags.medicationIcon,
                    child: Icon(
                      Icons.medication,
                      color: AppColors.primaryLight,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: DesignSystem.spaceLG),
              medicationsAsync.when(
                data: (medications) {
                  final pending = medications.where((m) => m.isDue && !m.isConfirmed).toList();
                  if (pending.isEmpty) {
                    return const Expanded(
                      child: EmptyState(
                        icon: Icons.check_circle_outline,
                        title: 'Todo al día',
                        subtitle: 'No tienes medicación pendiente para este momento.',
                      ),
                    );
                  }
                  return Expanded(
                    child: ListView.builder(
                      itemCount: medications.length,
                      itemBuilder: (context, index) {
                        final med = medications[index];
                        final isPending = med.isDue && !med.isConfirmed;
                        final isConfirmed = _confirmedId == med.id;
                        final medColor = _medicationColor(med.name);

                        return Padding(
                          padding: EdgeInsets.only(
                            left: DesignSystem.spaceSM,
                            bottom: DesignSystem.spaceSM,
                          ),
                          child: IntrinsicHeight(
                              child: Row(
                                crossAxisAlignment: CrossAxisAlignment.stretch,
                                children: [
                                  SizedBox(
                                    width: 48,
                                    child: Column(
                                      children: [
                                        Container(
                                          width: 20,
                                          height: 20,
                                          decoration: BoxDecoration(
                                            color: isPending ? medColor : AppColors.okGreenLight,
                                            shape: BoxShape.circle,
                                            border: Border.all(
                                              color: isPending
                                                  ? medColor
                                                  : AppColors.okGreenLight,
                                              width: 3,
                                            ),
                                          ),
                                        ),
                                        Expanded(
                                          child: Container(
                                            width: 3,
                                            color: index < medications.length - 1
                                                ? AppColors.highContrastText.withValues(alpha: 0.2)
                                                : Colors.transparent,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                const SizedBox(width: DesignSystem.spaceSM),
                                Expanded(
                                  child: AnimatedContainer(
                                    duration: AppAnimations.normal,
                                    curve: Curves.easeInOut,
                                    decoration: BoxDecoration(
                                      color: isConfirmed
                                          ? AppColors.okGreen.withValues(alpha: 0.15)
                                          : isPending
                                              ? AppColors.primaryDark
                                              : Colors.grey.shade800,
                                      borderRadius: BorderRadius.circular(Dimens.borderRadiusCard),
                                      border: Border.all(
                                        color: isPending
                                            ? medColor.withValues(alpha: 0.4)
                                            : Colors.transparent,
                                        width: 2,
                                      ),
                                    ),
                                    child: Padding(
                                      padding: const EdgeInsets.all(Dimens.paddingCard),
                                        child: Row(
                                          children: [
                                            Container(
                                              width: 72,
                                              height: 72,
                                              decoration: BoxDecoration(
                                                color: isConfirmed
                                                    ? AppColors.okGreenLight
                                                    : medColor,
                                                borderRadius: BorderRadius.circular(DesignSystem.radiusMD),
                                              ),
                                              child: AnimatedSwitcher(
                                                duration: AppAnimations.normal,
                                                child: isConfirmed
                                                    ? const Icon(Icons.check, color: Colors.white, size: 40, key: ValueKey('check'))
                                                    : Icon(
                                                        Icons.medication,
                                                        color: Colors.white,
                                                        size: 40,
                                                        key: const ValueKey('med'),
                                                      ),
                                              ),
                                            ),
                                          const SizedBox(width: DesignSystem.spaceMD),
                                          Expanded(
                                            child: Semantics(
                                              label: '${med.name}, ${med.dosage}, a las ${med.scheduleTime}',
                                              child: Column(
                                                crossAxisAlignment: CrossAxisAlignment.start,
                                                children: [
                                                  Text(
                                                    med.name,
                                                    style: const TextStyle(
                                                      fontSize: Dimens.fontSizeTitle,
                                                      fontWeight: FontWeight.bold,
                                                      color: AppColors.highContrastText,
                                                    ),
                                                  ),
                                                  const SizedBox(height: 4),
                                                  Text(
                                                    '${med.dosage} — ${med.scheduleTime}',
                                                    style: const TextStyle(
                                                      fontSize: Dimens.fontSizeBody,
                                                      color: AppColors.highContrastText,
                                                    ),
                                                  ),
                                                ],
                                              ),
                                            ),
                                          ),
                                          if (isPending && !isConfirmed)
                                            Semantics(
                                              label: 'Botón: Confirmar medicación ${med.name} como tomada',
                                              button: true,
                                              child: SizedBox(
                                                height: 72,
                                                child: ElevatedButton(
                                                  onPressed: () => _confirmMedication(med.id, med.name),
                                                  style: ElevatedButton.styleFrom(
                                                    backgroundColor: AppColors.okGreenLight,
                                                    foregroundColor: Colors.white,
                                                    shape: RoundedRectangleBorder(
                                                      borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
                                                    ),
                                                    textStyle: const TextStyle(
                                                      fontSize: Dimens.fontSizeButton,
                                                      fontWeight: FontWeight.bold,
                                                    ),
                                                  ),
                                                  child: const Row(
                                                    mainAxisSize: MainAxisSize.min,
                                                    children: [
                                                      Icon(Icons.check, size: 28),
                                                      SizedBox(width: 8),
                                                      Text('Tomada'),
                                                    ],
                                                  ),
                                                ),
                                              ),
                                            ),
                                          if (isConfirmed)
                                            const Padding(
                                              padding: EdgeInsets.only(right: 8),
                                              child: Icon(
                                                Icons.check_circle,
                                                color: AppColors.okGreenLight,
                                                size: 48,
                                              ),
                                            ),
                                        ],
                                      ),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        );
                      },
                    ),
                  );
                },
                loading: () => const Expanded(
                  child: SkeletonListLoader(itemCount: 3, itemHeight: 100, spacing: 12),
                ),
                error: (_, _) => const Expanded(
                  child: EmptyState(
                    icon: Icons.cloud_off,
                    title: 'No se pudieron cargar las medicaciones',
                    subtitle: 'Revisa tu conexión e inténtalo de nuevo.',
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
