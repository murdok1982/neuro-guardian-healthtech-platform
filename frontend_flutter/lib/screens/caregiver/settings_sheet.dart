import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../providers/settings_provider.dart';

class SettingsSheet extends ConsumerWidget {
  final WidgetRef ref;

  const SettingsSheet({super.key, required this.ref});

  @override
  Widget build(BuildContext context, WidgetRef widgetRef) {
    final settings = ref.watch(settingsProvider);
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('Ajustes de accesibilidad',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
          const SizedBox(height: 24),
          const Text('Tamaño de texto'),
          Slider(
            value: settings.fontSizeScale,
            min: 1.0,
            max: 2.0,
            divisions: 3,
            label: '${settings.fontSizeScale}x',
            onChanged: (v) => ref.read(settingsProvider.notifier).setFontSizeScale(v),
          ),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: const [Text('Normal'), Text('Grande'), Text('Muy grande'), Text('Máximo')],
          ),
          const SizedBox(height: 24),
          SwitchListTile(
            title: const Text('Modo alto contraste'),
            subtitle: const Text('Fondo negro, texto blanco y botones amarillos'),
            value: settings.themeOption == ThemeOption.highContrast,
            onChanged: (v) {
              ref.read(settingsProvider.notifier).setThemeOption(
                v ? ThemeOption.highContrast : ThemeOption.system,
              );
            },
          ),
          const SizedBox(height: 16),
          const Text('Filtro para daltonismo'),
          const SizedBox(height: 8),
          DropdownButton<String>(
            value: settings.colorBlindMode,
            isExpanded: true,
            items: const [
              DropdownMenuItem(value: 'normal', child: Text('Normal')),
              DropdownMenuItem(value: 'protanopia', child: Text('Protanopia')),
              DropdownMenuItem(value: 'deuteranopia', child: Text('Deuteranopia')),
              DropdownMenuItem(value: 'tritanopia', child: Text('Tritanopia')),
            ],
            onChanged: (v) {
              if (v != null) {
                ref.read(settingsProvider.notifier).setColorBlindModeAndEnabled(v);
              }
            },
          ),
        ],
      ),
    );
  }
}
