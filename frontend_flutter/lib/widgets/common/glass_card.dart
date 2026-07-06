import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';

enum GlassVariant { light, dark, primary, sos }

class GlassCard extends StatelessWidget {
  final Widget child;
  final GlassVariant variant;
  final double borderRadius;
  final EdgeInsetsGeometry? padding;
  final EdgeInsetsGeometry? margin;
  final double? width;
  final double? height;
  final VoidCallback? onTap;
  final double blur;

  const GlassCard({
    super.key,
    required this.child,
    this.variant = GlassVariant.light,
    this.borderRadius = DesignSystem.radiusLG,
    this.padding,
    this.margin,
    this.width,
    this.height,
    this.onTap,
    this.blur = 12,
  });

  Color get _backgroundColor {
    switch (variant) {
      case GlassVariant.light:
        return Colors.white.withValues(alpha: 0.6);
      case GlassVariant.dark:
        return Colors.black.withValues(alpha: 0.4);
      case GlassVariant.primary:
        return AppColors.primary.withValues(alpha: 0.25);
      case GlassVariant.sos:
        return AppColors.sosRed.withValues(alpha: 0.25);
    }
  }

  Color get _borderColor {
    switch (variant) {
      case GlassVariant.light:
        return Colors.white.withValues(alpha: 0.5);
      case GlassVariant.dark:
        return Colors.white.withValues(alpha: 0.15);
      case GlassVariant.primary:
        return AppColors.primaryLight.withValues(alpha: 0.4);
      case GlassVariant.sos:
        return AppColors.sosRed.withValues(alpha: 0.4);
    }
  }

  @override
  Widget build(BuildContext context) {
    final card = ClipRRect(
      borderRadius: BorderRadius.circular(borderRadius),
      child: BackdropFilter(
        filter: ui.ImageFilter.blur(sigmaX: blur, sigmaY: blur),
        child: Container(
          width: width,
          height: height,
          padding: padding ?? const EdgeInsets.all(Dimens.paddingCard),
          margin: margin ?? EdgeInsets.zero,
          decoration: BoxDecoration(
            color: _backgroundColor,
            borderRadius: BorderRadius.circular(borderRadius),
            border: Border.all(color: _borderColor, width: 1),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withValues(alpha: 0.08),
                blurRadius: 12,
                offset: const Offset(0, 4),
              ),
            ],
          ),
          child: child,
        ),
      ),
    );

    if (onTap != null) {
      return GestureDetector(onTap: onTap, child: card);
    }
    return card;
  }
}
