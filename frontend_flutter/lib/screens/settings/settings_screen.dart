import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../providers/settings_provider.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';

class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final settings = ref.watch(settingsProvider);

    return Scaffold(
      backgroundColor: AppColors.backgroundLight,
      appBar: AppBar(
        title: const Text('Ajustes'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(Dimens.paddingScreen),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(Dimens.paddingCard),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Tamaño de texto',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Escala: ${settings.fontSizeScale}x',
                    style: const TextStyle(fontSize: 14, color: Colors.grey),
                  ),
                  Slider(
                    value: settings.fontSizeScale,
                    min: 1.0,
                    max: 2.0,
                    divisions: 3,
                    label: '${settings.fontSizeScale}x',
                    onChanged: (v) =>
                        ref.read(settingsProvider.notifier).setFontSizeScale(v),
                  ),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: const [
                      Text('Normal'),
                      Text('Grande'),
                      Text('Muy grande'),
                      Text('Máximo'),
                    ],
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(Dimens.paddingCard),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Tema',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 12),
                  _ThemeOptionTile(
                    title: 'Sistema',
                    subtitle: 'Sigue la configuración del dispositivo',
                    icon: Icons.settings_suggest,
                    isSelected: settings.themeOption == ThemeOption.system,
                    onTap: () => ref.read(settingsProvider.notifier).setThemeOption(ThemeOption.system),
                  ),
                  _ThemeOptionTile(
                    title: 'Claro',
                    subtitle: 'Fondo claro, texto oscuro',
                    icon: Icons.light_mode,
                    isSelected: settings.themeOption == ThemeOption.light,
                    onTap: () => ref.read(settingsProvider.notifier).setThemeOption(ThemeOption.light),
                  ),
                  _ThemeOptionTile(
                    title: 'Oscuro',
                    subtitle: 'Fondo oscuro, texto claro',
                    icon: Icons.dark_mode,
                    isSelected: settings.themeOption == ThemeOption.dark,
                    onTap: () => ref.read(settingsProvider.notifier).setThemeOption(ThemeOption.dark),
                  ),
                  _ThemeOptionTile(
                    title: 'Alto contraste',
                    subtitle: 'Fondo negro, texto blanco, botones amarillos',
                    icon: Icons.contrast,
                    isSelected: settings.themeOption == ThemeOption.highContrast,
                    onTap: () => ref.read(settingsProvider.notifier).setThemeOption(ThemeOption.highContrast),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(Dimens.paddingCard),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Filtro para daltonismo',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 12),
                  DropdownButtonFormField<String>(
                    value: settings.colorBlindMode,
                    decoration: const InputDecoration(
                      labelText: 'Modo',
                      border: OutlineInputBorder(),
                    ),
                    items: const [
                      DropdownMenuItem(value: 'normal', child: Text('Normal')),
                      DropdownMenuItem(value: 'protanopia', child: Text('Protanopia (rojo-verde)')),
                      DropdownMenuItem(value: 'deuteranopia', child: Text('Deuteranopia (rojo-verde)')),
                      DropdownMenuItem(value: 'tritanopia', child: Text('Tritanopia (azul-amarillo)')),
                    ],
                    onChanged: (v) {
                      if (v != null) {
                        ref.read(settingsProvider.notifier).setColorBlindMode(v);
                        ref.read(settingsProvider.notifier).setColorBlindEnabled(v != 'normal');
                      }
                    },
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

class _ThemeOptionTile extends StatelessWidget {
  final String title;
  final String subtitle;
  final IconData icon;
  final bool isSelected;
  final VoidCallback onTap;

  const _ThemeOptionTile({
    required this.title,
    required this.subtitle,
    required this.icon,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: Icon(icon, color: isSelected ? AppColors.primary : null),
      title: Text(title),
      subtitle: Text(subtitle),
      trailing: isSelected ? const Icon(Icons.check, color: AppColors.primary) : null,
      onTap: onTap,
    );
  }
}
