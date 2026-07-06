import 'package:flutter/material.dart';

class AppColors {
  static const primary = Color(0xFF1565C0);
  static const primaryLight = Color(0xFF5E92F3);
  static const primaryDark = Color(0xFF003C8F);
  static const sosRed = Color(0xFFD32F2F);
  static const sosRedLight = Color(0xFFFF5252);
  static const okGreen = Color(0xFF388E3C);
  static const okGreenLight = Color(0xFF4CAF50);
  static const warningAmber = Color(0xFFFFA000);
  static const warningOrange = Color(0xFFE65100);
  static const backgroundLight = Color(0xFFF5F5F5);
  static const surfaceLight = Colors.white;
  static const textPrimary = Color(0xFF212121);
  static const textSecondary = Color(0xFF5D5D5D);
  static const textOnDarkPrimary = Colors.white;
  static const textOnDarkSecondary = Color(0xFFBDBDBD);
  static const highContrastBg = Colors.black;
  static const highContrastText = Colors.white;
  static const highContrastButton = Color(0xFFFFFF00);
  static const highContrastBorder = Color(0xFFFFFFFF);
  static const accessibleBlue = Color(0xFF0D47A1);

  static const surfaceContainerHighest = Color(0xFFE9E9E9);
  static const surfaceContainerLow = Color(0xFFF4F4F4);
  static const errorContainer = Color(0xFFFFDAD6);
  static const onErrorContainer = Color(0xFF410002);
  static const secondaryContainer = Color(0xFFC8E6FF);
  static const tertiaryContainer = Color(0xFFFFD8E4);

  static const shadowLight1 = Color(0x14000000);
  static const shadowLight2 = Color(0x1A000000);
  static const shadowLight3 = Color(0x1F000000);
  static const shadowLight4 = Color(0x24000000);
  static const shadowLight5 = Color(0x2A000000);

  static const primaryActive = Color(0xFF0D47A1);
  static const primaryHover = Color(0xFF1E88E5);
  static const primaryFocus = Color(0xFF42A5F5);
  static const primaryPressed = Color(0xFF0D47A1);

  static const secondaryActive = Color(0xFF00796B);
  static const secondaryHover = Color(0xFF00897B);
  static const secondaryFocus = Color(0xFF26A69A);
  static const secondaryPressed = Color(0xFF00695C);

  static Color sosRedWithOpacity(double opacity) => sosRed.withValues(alpha: opacity);
  static Color primaryWithOpacity(double opacity) => primary.withValues(alpha: opacity);
  static Color greenWithOpacity(double opacity) => okGreen.withValues(alpha: opacity);
}
