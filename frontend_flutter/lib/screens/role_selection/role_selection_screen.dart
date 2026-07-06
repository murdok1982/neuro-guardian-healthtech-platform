import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../router/route_names.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';

class RoleSelectionScreen extends StatelessWidget {
  const RoleSelectionScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        width: double.infinity,
        height: double.infinity,
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [
              AppColors.primary,
              AppColors.primaryDark,
            ],
          ),
        ),
        child: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(Dimens.paddingScreen),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const Spacer(flex: 2),
                const Icon(
                  Icons.psychology,
                  size: 100,
                  color: Colors.white,
                ),
                const SizedBox(height: 24),
                Text(
                  '¿Quién eres?',
                  style: Theme.of(context).textTheme.displayLarge?.copyWith(
                        color: Colors.white,
                        fontSize: 36,
                      ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 8),
                Text(
                  'Elige tu perfil para continuar',
                  style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                        color: Colors.white70,
                      ),
                  textAlign: TextAlign.center,
                ),
                const Spacer(flex: 1),
                SizedBox(
                  width: double.infinity,
                  height: 100,
                  child: ElevatedButton.icon(
                    onPressed: () =>
                        context.push(RouteNames.register, extra: false),
                    icon: const Icon(Icons.person, size: 48),
                    label: const Text(
                      'Soy paciente',
                      style: TextStyle(fontSize: 24),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.white,
                      foregroundColor: AppColors.primary,
                      shape: RoundedRectangleBorder(
                        borderRadius:
                            BorderRadius.circular(Dimens.borderRadiusButton),
                      ),
                      elevation: 6,
                    ),
                  ),
                ),
                const SizedBox(height: 24),
                SizedBox(
                  width: double.infinity,
                  height: 100,
                  child: ElevatedButton.icon(
                    onPressed: () =>
                        context.push(RouteNames.register, extra: true),
                    icon: const Icon(Icons.shield, size: 48),
                    label: const Text(
                      'Soy cuidador',
                      style: TextStyle(fontSize: 24),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.white,
                      foregroundColor: AppColors.primary,
                      shape: RoundedRectangleBorder(
                        borderRadius:
                            BorderRadius.circular(Dimens.borderRadiusButton),
                      ),
                      elevation: 6,
                    ),
                  ),
                ),
                const SizedBox(height: 24),
                Semantics(
                  label: 'Botón: Ya tengo cuenta, Ir a inicio de sesión',
                  button: true,
                  child: TextButton(
                    onPressed: () =>
                        context.push(RouteNames.login),
                    child: const Text(
                      'Ya tengo cuenta — Iniciar sesión',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: Dimens.fontSizeBody,
                        fontWeight: FontWeight.bold,
                        decoration: TextDecoration.underline,
                        decorationThickness: 2,
                      ),
                    ),
                  ),
                ),
                const Spacer(flex: 2),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
