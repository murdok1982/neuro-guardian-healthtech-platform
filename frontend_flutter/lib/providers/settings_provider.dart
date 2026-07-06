import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

enum ThemeOption { system, light, dark, highContrast }

class SettingsState {
  final double fontSizeScale;
  final ThemeOption themeOption;
  final bool colorBlindEnabled;
  final String colorBlindMode;

  const SettingsState({
    this.fontSizeScale = 1.0,
    this.themeOption = ThemeOption.system,
    this.colorBlindEnabled = false,
    this.colorBlindMode = 'normal',
  });

  SettingsState copyWith({
    double? fontSizeScale,
    ThemeOption? themeOption,
    bool? colorBlindEnabled,
    String? colorBlindMode,
  }) {
    return SettingsState(
      fontSizeScale: fontSizeScale ?? this.fontSizeScale,
      themeOption: themeOption ?? this.themeOption,
      colorBlindEnabled: colorBlindEnabled ?? this.colorBlindEnabled,
      colorBlindMode: colorBlindMode ?? this.colorBlindMode,
    );
  }
}

class SettingsNotifier extends StateNotifier<SettingsState> {
  SettingsNotifier() : super(const SettingsState());

  Future<void> load() async {
    final prefs = await SharedPreferences.getInstance();
    state = SettingsState(
      fontSizeScale: prefs.getDouble('fontSizeScale') ?? 1.0,
      themeOption: ThemeOption.values[prefs.getInt('themeOption') ?? 0],
      colorBlindEnabled: prefs.getBool('colorBlindEnabled') ?? false,
      colorBlindMode: prefs.getString('colorBlindMode') ?? 'normal',
    );
  }

  Future<void> setFontSizeScale(double scale) async {
    state = state.copyWith(fontSizeScale: scale);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setDouble('fontSizeScale', scale);
  }

  Future<void> setThemeOption(ThemeOption option) async {
    state = state.copyWith(themeOption: option);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setInt('themeOption', option.index);
  }

  Future<void> setColorBlindEnabled(bool enabled) async {
    state = state.copyWith(colorBlindEnabled: enabled);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('colorBlindEnabled', enabled);
  }

  Future<void> setColorBlindMode(String mode) async {
    state = state.copyWith(colorBlindMode: mode);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('colorBlindMode', mode);
  }

  Future<void> setColorBlindModeAndEnabled(String mode) async {
    final enabled = mode != 'normal';
    state = state.copyWith(colorBlindMode: mode, colorBlindEnabled: enabled);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('colorBlindMode', mode);
    await prefs.setBool('colorBlindEnabled', enabled);
  }
}

final settingsProvider = StateNotifierProvider<SettingsNotifier, SettingsState>(
  (_) => SettingsNotifier(),
);
