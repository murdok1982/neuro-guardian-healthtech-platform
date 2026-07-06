import 'dart:math';
import 'package:flutter/material.dart';
import '../../theme/design_system.dart';

enum BentoSize { small, medium, large, tall, wide }

class BentoTile {
  final Widget child;
  final BentoSize size;
  final Color? backgroundColor;
  final VoidCallback? onTap;

  const BentoTile({
    required this.child,
    this.size = BentoSize.medium,
    this.backgroundColor,
    this.onTap,
  });
}

class BentoGrid extends StatelessWidget {
  final List<BentoTile> tiles;
  final double spacing;
  final double aspectRatio;

  const BentoGrid({
    super.key,
    required this.tiles,
    this.spacing = DesignSystem.spaceMD,
    this.aspectRatio = 1.0,
  });

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final totalWidth = constraints.maxWidth;
        final colWidth = (totalWidth - spacing) / 2;

        double totalHeight = 0;
        int colIndex = 0;
        double currentRowHeight = 0;

        final positionMap = <int, Rect>{};

        for (int i = 0; i < tiles.length; i++) {
          final tile = tiles[i];
          final size = _sizeFor(tile.size, colWidth);

          if (colIndex + size.cols > 2) {
            colIndex = 0;
            totalHeight += currentRowHeight + spacing;
            currentRowHeight = 0;
          }

          final top = totalHeight;
          final left = colIndex * (colWidth + spacing);
          final w = size.cols * colWidth + (size.cols - 1) * spacing;
          final h = size.rows * colWidth * aspectRatio + (size.rows - 1) * spacing;

          positionMap[i] = Rect.fromLTWH(left, top, w, h);

          currentRowHeight = max(currentRowHeight, h);
          colIndex += size.cols;
        }

        totalHeight += currentRowHeight;

        return SizedBox(
          width: totalWidth,
          height: totalHeight,
          child: Stack(
            children: [
              for (int i = 0; i < tiles.length; i++)
                Positioned(
                  left: positionMap[i]!.left,
                  top: positionMap[i]!.top,
                  width: positionMap[i]!.width,
                  height: positionMap[i]!.height,
                  child: tiles[i].onTap != null
                      ? Material(
                          color: Colors.transparent,
                          child: InkWell(
                            onTap: tiles[i].onTap,
                            borderRadius: BorderRadius.circular(DesignSystem.radiusLG),
                            child: _TileContainer(
                              tile: tiles[i],
                              width: positionMap[i]!.width,
                              height: positionMap[i]!.height,
                            ),
                          ),
                        )
                      : _TileContainer(
                          tile: tiles[i],
                          width: positionMap[i]!.width,
                          height: positionMap[i]!.height,
                        ),
                ),
            ],
          ),
        );
      },
    );
  }

  _BentoSizeInfo _sizeFor(BentoSize size, double colWidth) {
    switch (size) {
      case BentoSize.small:
        return _BentoSizeInfo(1, 1);
      case BentoSize.medium:
        return _BentoSizeInfo(1, 1);
      case BentoSize.large:
        return _BentoSizeInfo(2, 2);
      case BentoSize.tall:
        return _BentoSizeInfo(1, 2);
      case BentoSize.wide:
        return _BentoSizeInfo(2, 1);
    }
  }
}

class _BentoSizeInfo {
  final int cols;
  final int rows;
  const _BentoSizeInfo(this.cols, this.rows);
}

class _TileContainer extends StatelessWidget {
  final BentoTile tile;
  final double width;
  final double height;

  const _TileContainer({
    required this.tile,
    required this.width,
    required this.height,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: width,
      height: height,
      padding: const EdgeInsets.all(DesignSystem.spaceMD),
      decoration: BoxDecoration(
        color: tile.backgroundColor ?? Theme.of(context).colorScheme.surfaceContainerHighest.withValues(alpha: 0.6),
        borderRadius: BorderRadius.circular(DesignSystem.radiusLG),
        boxShadow: DesignSystem.elevation2,
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(DesignSystem.radiusLG - 2),
        child: tile.child,
      ),
    );
  }
}
