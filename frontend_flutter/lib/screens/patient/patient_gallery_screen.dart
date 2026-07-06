import 'package:flutter/material.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';

class PatientGalleryScreen extends StatelessWidget {
  const PatientGalleryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.highContrastBg,
      appBar: AppBar(
        title: Semantics(
          label: 'Pantalla de galería',
          child: const Text(
            'Galería',
            style: TextStyle(color: AppColors.highContrastText),
          ),
        ),
        backgroundColor: AppColors.highContrastBg,
        iconTheme: const IconThemeData(color: AppColors.highContrastText),
      ),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(Dimens.paddingScreen),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Container(
                width: 120,
                height: 120,
                decoration: BoxDecoration(
                  color: AppColors.primaryLight.withValues(alpha: 0.15),
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  Icons.photo_library,
                  size: 64,
                  color: AppColors.primaryLight,
                ),
              ),
              const SizedBox(height: DesignSystem.spaceXL),
              Text(
                'Memoria Asistida',
                style: Theme.of(context).textTheme.displayLarge?.copyWith(
                      color: AppColors.highContrastText,
                      fontSize: 32,
                    ),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: DesignSystem.spaceMD),
              Text(
                'Próximamente podrás ver fotos de tus seres queridos aquí.\n'
                'Esta función te ayudará a recordar momentos especiales.',
                style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                      color: Colors.white70,
                    ),
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
