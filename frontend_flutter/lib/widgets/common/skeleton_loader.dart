import 'package:flutter/material.dart';
import '../../theme/design_system.dart';

class SkeletonLoader extends StatefulWidget {
  final double width;
  final double height;
  final double borderRadius;
  final Color? baseColor;
  final Color? highlightColor;

  const SkeletonLoader({
    super.key,
    this.width = double.infinity,
    required this.height,
    this.borderRadius = DesignSystem.radiusSM,
    this.baseColor,
    this.highlightColor,
  });

  @override
  State<SkeletonLoader> createState() => _SkeletonLoaderState();
}

class _SkeletonLoaderState extends State<SkeletonLoader>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _animation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1500),
    )..repeat();
    _animation = Tween<double>(begin: -2, end: 2).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOutSine),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final base = widget.baseColor ?? (isDark ? Colors.grey.shade800 : Colors.grey.shade300);
    final highlight = widget.highlightColor ?? (isDark ? Colors.grey.shade700 : Colors.grey.shade100);

    return AnimatedBuilder(
      animation: _animation,
      builder: (context, child) {
        return Container(
          width: widget.width,
          height: widget.height,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(widget.borderRadius),
            gradient: LinearGradient(
              begin: Alignment(_animation.value - 1, 0),
              end: Alignment(_animation.value, 0),
              colors: [base, highlight, base],
              stops: const [0.0, 0.5, 1.0],
            ),
          ),
        );
      },
    );
  }
}

class SkeletonListLoader extends StatelessWidget {
  final int itemCount;
  final double itemHeight;
  final double spacing;

  const SkeletonListLoader({
    super.key,
    this.itemCount = 3,
    this.itemHeight = 80,
    this.spacing = 12,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      children: List.generate(
        itemCount,
        (index) => Padding(
          padding: EdgeInsets.only(bottom: spacing),
          child: SkeletonLoader(height: itemHeight),
        ),
      ),
    );
  }
}

class SkeletonCardLoader extends StatelessWidget {
  final int itemCount;

  const SkeletonCardLoader({super.key, this.itemCount = 2});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: List.generate(
        itemCount,
        (index) => Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: Card(
            elevation: 0,
            color: Theme.of(context).brightness == Brightness.dark
                ? Colors.grey.shade900
                : Colors.white,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(DesignSystem.radiusLG),
            ),
            child: Padding(
              padding: const EdgeInsets.all(DesignSystem.spaceMD),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      const SkeletonLoader(width: 48, height: 48, borderRadius: 24),
                      const SizedBox(width: DesignSystem.spaceSM),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: const [
                            SkeletonLoader(width: 160, height: 18),
                            SizedBox(height: 6),
                            SkeletonLoader(width: 100, height: 14),
                          ],
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: DesignSystem.spaceSM),
                  const SkeletonLoader(height: 14),
                  const SizedBox(height: 6),
                  const SkeletonLoader(width: 120, height: 14),
                  const SizedBox(height: DesignSystem.spaceSM),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.end,
                    children: const [
                      SkeletonLoader(width: 100, height: 36, borderRadius: 18),
                      SizedBox(width: DesignSystem.spaceXS),
                      SkeletonLoader(width: 100, height: 36, borderRadius: 18),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class SkeletonCircleLoader extends StatelessWidget {
  final double size;

  const SkeletonCircleLoader({super.key, this.size = 48});

  @override
  Widget build(BuildContext context) {
    return SkeletonLoader(
      width: size,
      height: size,
      borderRadius: size / 2,
    );
  }
}

class SkeletonTextLines extends StatelessWidget {
  final int lines;
  final double spacing;

  const SkeletonTextLines({super.key, this.lines = 3, this.spacing = 8});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: List.generate(lines, (index) {
        final width = index == lines - 1 ? 0.6 : 1.0;
        return Padding(
          padding: EdgeInsets.only(bottom: spacing),
          child: SkeletonLoader(
            width: MediaQuery.of(context).size.width * width,
            height: 14,
          ),
        );
      }),
    );
  }
}
