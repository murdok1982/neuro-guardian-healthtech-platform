import 'package:flutter/material.dart';

class Dimens {
  static const double buttonHeight = 56;
  static const double giantButtonSize = 80;
  static const double iconSizeLarge = 48;
  static const double iconSizeExtraLarge = 64;
  static const double paddingScreen = 24;
  static const double paddingCard = 16;
  static const double borderRadiusCard = 16;
  static const double borderRadiusButton = 28;
  static const double fontSizeDisplay = 32;
  static const double fontSizeTitle = 24;
  static const double fontSizeBody = 20;
  static const double fontSizeButton = 22;
  static const double fontSizeSmall = 16;

  static double scaleFactor = 1.0;

  static double scale(double size) => size * scaleFactor;

  static TextStyle textStyle({
    required double fontSize,
    FontWeight? fontWeight,
    Color? color,
    double? height,
  }) {
    return TextStyle(
      fontSize: scale(fontSize),
      fontWeight: fontWeight,
      color: color,
      height: height,
    );
  }

  static void updateScale(double factor) {
    scaleFactor = factor.clamp(1.0, 2.0);
  }
}
