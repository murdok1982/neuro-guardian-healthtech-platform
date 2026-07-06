import 'package:flutter/material.dart';
import '../../theme/colors.dart';
import '../../theme/design_system.dart';
import '../../theme/animations.dart';
import '../../widgets/common/glass_card.dart';
import '../../widgets/common/skeleton_loader.dart';

class AnimatedStatsRow extends StatefulWidget {
  final int activePatients;
  final int alerts;

  const AnimatedStatsRow({super.key, required this.activePatients, required this.alerts});

  @override
  State<AnimatedStatsRow> createState() => _AnimatedStatsRowState();
}

class _AnimatedStatsRowState extends State<AnimatedStatsRow>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _fadeAnim;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: AppAnimations.slow,
    )..forward();
    _fadeAnim = CurvedAnimation(parent: _controller, curve: Curves.easeOut);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return FadeTransition(
      opacity: _fadeAnim,
      child: Row(
        children: [
          Expanded(
            child: GlassCard(
              variant: GlassVariant.primary,
              child: Column(
                children: [
                  Icon(Icons.people, size: 28, color: AppColors.primary),
                  const SizedBox(height: DesignSystem.spaceXS),
                  Text(
                    '${widget.activePatients}',
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: AppColors.primary,
                    ),
                  ),
                  Text(
                    'Pacientes',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(width: DesignSystem.spaceSM),
          Expanded(
            child: GlassCard(
              variant: widget.alerts > 0 ? GlassVariant.sos : GlassVariant.light,
              child: Column(
                children: [
                  Icon(
                    widget.alerts > 0 ? Icons.warning : Icons.check_circle,
                    size: 28,
                    color: widget.alerts > 0 ? AppColors.sosRed : AppColors.okGreen,
                  ),
                  const SizedBox(height: DesignSystem.spaceXS),
                  Text(
                    '${widget.alerts}',
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: widget.alerts > 0 ? AppColors.sosRed : AppColors.okGreen,
                    ),
                  ),
                  Text(
                    'Alertas',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class AnimatedStatsRowSkeleton extends StatelessWidget {
  const AnimatedStatsRowSkeleton({super.key});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: SkeletonLoader(height: 100, borderRadius: DesignSystem.radiusLG),
        ),
        const SizedBox(width: DesignSystem.spaceSM),
        Expanded(
          child: SkeletonLoader(height: 100, borderRadius: DesignSystem.radiusLG),
        ),
      ],
    );
  }
}
