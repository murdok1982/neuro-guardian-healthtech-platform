import 'package:flutter/material.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';

class ErrorBoundary extends StatefulWidget {
  final Widget child;

  const ErrorBoundary({required this.child, super.key});

  @override
  State<ErrorBoundary> createState() => _ErrorBoundaryState();
}

class _ErrorBoundaryState extends State<ErrorBoundary>
    with SingleTickerProviderStateMixin {
  bool _hasError = false;
  late AnimationController _bounceController;

  @override
  void initState() {
    super.initState();
    _bounceController = AnimationController(
      vsync: this,
      duration: DesignSystem.animNormal,
    );
  }

  @override
  void dispose() {
    _bounceController.dispose();
    super.dispose();
  }

  void _retry() {
    _bounceController.forward().then((_) {
      _bounceController.reverse();
      setState(() {
        _hasError = false;
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_hasError) {
      final isDark = Theme.of(context).brightness == Brightness.dark;
      final bgColor = isDark ? AppColors.highContrastBg : AppColors.backgroundLight;
      final textColor = isDark ? AppColors.highContrastText : AppColors.textPrimary;

      return Scaffold(
        backgroundColor: bgColor,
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
                    color: AppColors.sosRed.withValues(alpha: 0.1),
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(
                    Icons.sentiment_dissatisfied,
                    size: 64,
                    color: AppColors.sosRed,
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceLG),
                Text(
                  '¡Ups! Algo salió mal',
                  style: Theme.of(context).textTheme.displayMedium?.copyWith(
                        color: textColor,
                      ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: DesignSystem.spaceSM),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: DesignSystem.spaceLG),
                  child: Text(
                    'No te preocupes, no es tu culpa. Toca el botón para intentarlo de nuevo.',
                    style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                          color: isDark ? Colors.white70 : AppColors.textSecondary,
                        ),
                    textAlign: TextAlign.center,
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceXL),
                AnimatedBuilder(
                  animation: _bounceController,
                  builder: (context, child) {
                    return Transform.scale(
                      scale: 1 + _bounceController.value * 0.05,
                      child: child,
                    );
                  },
                  child: ElevatedButton.icon(
                    onPressed: _retry,
                    icon: const Icon(Icons.refresh),
                    label: const Text('Reintentar'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: AppColors.primary,
                      foregroundColor: Colors.white,
                      minimumSize: const Size(220, Dimens.buttonHeight),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
                      ),
                      elevation: 4,
                    ),
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceMD),
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pushNamedAndRemoveUntil(
                      '/',
                      (route) => false,
                    );
                  },
                  child: const Text(
                    'Volver al inicio',
                    style: TextStyle(fontSize: 16),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    }
    return FlutterErrorBoundary(
      onError: (details) {
        setState(() {
          _hasError = true;
        });
      },
      child: widget.child,
    );
  }
}

class FlutterErrorBoundary extends StatefulWidget {
  final Widget child;
  final void Function(FlutterErrorDetails details) onError;

  const FlutterErrorBoundary({
    required this.child,
    required this.onError,
    super.key,
  });

  @override
  State<FlutterErrorBoundary> createState() => _FlutterErrorBoundaryState();
}

class _FlutterErrorBoundaryState extends State<FlutterErrorBoundary> {
  @override
  Widget build(BuildContext context) {
    return widget.child;
  }
}
