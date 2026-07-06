import 'package:flutter/material.dart';
import '../../theme/colors.dart';
import '../../theme/design_system.dart';

enum EmptyVariant { generic, medication, patients, alerts, connection, error }

class EmptyState extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final String? actionLabel;
  final VoidCallback? onAction;
  final EmptyVariant variant;
  final bool animated;

  const EmptyState({
    super.key,
    required this.icon,
    required this.title,
    required this.subtitle,
    this.actionLabel,
    this.onAction,
    this.variant = EmptyVariant.generic,
    this.animated = false,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Center(
      child: Padding(
        padding: const EdgeInsets.all(DesignSystem.spaceLG),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            _buildIllustration(isDark),
            const SizedBox(height: DesignSystem.spaceMD),
            Text(
              title,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                color: isDark ? Colors.white : AppColors.textPrimary,
              ),
            ),
            const SizedBox(height: DesignSystem.spaceXS),
            Text(
              subtitle,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                color: isDark ? Colors.white70 : AppColors.textSecondary,
              ),
            ),
            if (actionLabel != null && onAction != null) ...[
              const SizedBox(height: DesignSystem.spaceLG),
              SizedBox(
                height: 52,
                child: FilledButton.icon(
                  onPressed: onAction,
                  icon: Icon(variant == EmptyVariant.error ? Icons.refresh : Icons.add),
                  label: Text(actionLabel!),
                  style: FilledButton.styleFrom(
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(DesignSystem.radiusXL),
                    ),
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildIllustration(bool isDark) {
    final baseColor = isDark ? Colors.grey.shade700 : Colors.grey.shade300;
    final iconColor = isDark ? Colors.grey.shade500 : Colors.grey.shade500;

    return Container(
      width: 100,
      height: 100,
      decoration: BoxDecoration(
        color: baseColor.withValues(alpha: 0.3),
        shape: BoxShape.circle,
      ),
      child: Icon(
        icon,
        size: 48,
        color: iconColor,
      ),
    );
  }
}
