import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../../theme/dimens.dart';

class GiantButton extends StatelessWidget {
  final String label;
  final IconData icon;
  final VoidCallback onPressed;
  final Color? backgroundColor;
  final Color? foregroundColor;
  final double height;
  final double? width;
  final String? semanticLabel;

  const GiantButton({
    super.key,
    required this.label,
    required this.icon,
    required this.onPressed,
    this.backgroundColor,
    this.foregroundColor,
    this.height = 80,
    this.width,
    this.semanticLabel,
  });

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: semanticLabel ?? 'Botón: $label',
      button: true,
      enabled: true,
      child: SizedBox(
        width: width ?? double.infinity,
        height: height,
        child: ElevatedButton.icon(
          onPressed: () {
            HapticFeedback.heavyImpact();
            onPressed();
          },
          icon: Icon(icon, size: Dimens.iconSizeLarge),
          label: Text(
            label,
            style: const TextStyle(fontSize: Dimens.fontSizeButton),
          ),
          style: ElevatedButton.styleFrom(
            backgroundColor: backgroundColor ?? Theme.of(context).colorScheme.primary,
            foregroundColor: foregroundColor ?? Colors.white,
            minimumSize: const Size(0, 64),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
            ),
            elevation: 4,
          ),
        ),
      ),
    );
  }
}
