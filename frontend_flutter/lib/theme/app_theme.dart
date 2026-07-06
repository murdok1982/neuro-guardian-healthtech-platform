import 'package:flutter/material.dart';
import 'colors.dart';
import 'dimens.dart';

class AppTheme {
  static ThemeData _baseTheme({
    required Brightness brightness,
    required Color seed,
    required Color scaffoldBg,
    required ColorScheme colorScheme,
    required Color textPrimary,
    required Color textSecondary,
    Color? buttonBg,
    Color? buttonFg,
    Color? cardBg,
    Color? cardBorder,
    Color? appBarBg,
  }) {
    return ThemeData(
      useMaterial3: true,
      brightness: brightness,
      colorScheme: colorScheme,
      scaffoldBackgroundColor: scaffoldBg,
      fontFamily: 'Roboto',
      textTheme: TextTheme(
        displayLarge: Dimens.textStyle(
          fontSize: 32,
          fontWeight: FontWeight.bold,
          color: textPrimary,
        ),
        displayMedium: Dimens.textStyle(
          fontSize: 28,
          fontWeight: FontWeight.bold,
          color: textPrimary,
        ),
        titleLarge: Dimens.textStyle(
          fontSize: 24,
          fontWeight: FontWeight.w600,
          color: textPrimary,
        ),
        titleMedium: Dimens.textStyle(
          fontSize: 20,
          fontWeight: FontWeight.w600,
          color: textPrimary,
        ),
        bodyLarge: Dimens.textStyle(
          fontSize: 18,
          color: textPrimary,
        ),
        bodyMedium: Dimens.textStyle(
          fontSize: 16,
          color: textSecondary,
        ),
        bodySmall: Dimens.textStyle(
          fontSize: 14,
          color: textSecondary,
        ),
        labelLarge: Dimens.textStyle(
          fontSize: Dimens.fontSizeButton,
          fontWeight: FontWeight.w600,
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          minimumSize: Size(double.infinity, Dimens.buttonHeight),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
          ),
          textStyle: Dimens.textStyle(
            fontSize: Dimens.fontSizeButton,
            fontWeight: FontWeight.w600,
          ),
          backgroundColor: buttonBg,
          foregroundColor: buttonFg,
        ),
      ),
      cardTheme: CardThemeData(
        elevation: cardBorder != null ? 0 : 2,
        color: cardBg,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(Dimens.borderRadiusCard),
          side: cardBorder != null ? BorderSide(color: cardBorder, width: 3) : BorderSide.none,
        ),
        margin: const EdgeInsets.symmetric(
          horizontal: Dimens.paddingScreen,
          vertical: 8,
        ),
      ),
      appBarTheme: AppBarTheme(
        centerTitle: false,
        elevation: 0,
        backgroundColor: appBarBg ?? scaffoldBg,
        titleTextStyle: Dimens.textStyle(
          fontSize: 20,
          fontWeight: FontWeight.w600,
          color: textPrimary,
        ),
        iconTheme: IconThemeData(color: textPrimary),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: brightness == Brightness.dark ? Colors.grey.shade800 : Colors.white,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
        ),
        contentPadding: const EdgeInsets.symmetric(
          horizontal: Dimens.paddingCard,
          vertical: 16,
        ),
        labelStyle: Dimens.textStyle(fontSize: 16, color: textSecondary),
      ),
      dividerTheme: DividerThemeData(
        color: textSecondary.withValues(alpha: 0.3),
        thickness: 1,
      ),
      floatingActionButtonTheme: FloatingActionButtonThemeData(
        backgroundColor: buttonBg ?? seed,
        foregroundColor: buttonFg ?? Colors.white,
      ),
    );
  }

  static ThemeData get lightTheme {
    return _baseTheme(
      brightness: Brightness.light,
      seed: AppColors.primary,
      scaffoldBg: AppColors.backgroundLight,
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.primary,
        brightness: Brightness.light,
      ),
      textPrimary: AppColors.textPrimary,
      textSecondary: AppColors.textSecondary,
      cardBg: AppColors.surfaceLight,
    );
  }

  static ThemeData get darkTheme {
    return _baseTheme(
      brightness: Brightness.dark,
      seed: AppColors.primaryLight,
      scaffoldBg: const Color(0xFF121212),
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.primaryLight,
        brightness: Brightness.dark,
      ),
      textPrimary: Colors.white,
      textSecondary: Colors.white70,
      cardBg: const Color(0xFF1E1E1E),
      appBarBg: const Color(0xFF121212),
    );
  }

  static ThemeData get highContrastTheme {
    return _baseTheme(
      brightness: Brightness.dark,
      seed: AppColors.primaryLight,
      scaffoldBg: AppColors.highContrastBg,
      colorScheme: const ColorScheme.dark(
        primary: AppColors.highContrastButton,
        surface: AppColors.highContrastBg,
        onSurface: AppColors.highContrastText,
        error: AppColors.sosRedLight,
        onError: Colors.white,
      ),
      textPrimary: AppColors.highContrastText,
      textSecondary: AppColors.highContrastText,
      buttonBg: AppColors.highContrastButton,
      buttonFg: Colors.black,
      cardBg: AppColors.highContrastBg,
      cardBorder: AppColors.highContrastBorder,
      appBarBg: AppColors.highContrastBg,
    );
  }
}
