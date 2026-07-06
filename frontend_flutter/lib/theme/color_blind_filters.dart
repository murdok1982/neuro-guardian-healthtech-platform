import 'dart:ui' show ColorFilter;

class ColorBlindFilters {
  static const _sepia = [
    0.393, 0.769, 0.189, 0, 0,
    0.349, 0.686, 0.168, 0, 0,
    0.272, 0.534, 0.131, 0, 0,
    0, 0, 0, 1, 0,
  ];

  static const _protanopia = [
    0.567, 0.433, 0, 0, 0,
    0.558, 0.442, 0, 0, 0,
    0, 0.242, 0.758, 0, 0,
    0, 0, 0, 1, 0,
  ];

  static const _deuteranopia = [
    0.625, 0.375, 0, 0, 0,
    0.7, 0.3, 0, 0, 0,
    0, 0.3, 0.7, 0, 0,
    0, 0, 0, 1, 0,
  ];

  static const _tritanopia = [
    0.95, 0.05, 0, 0, 0,
    0, 0.433, 0.567, 0, 0,
    0, 0.475, 0.525, 0, 0,
    0, 0, 0, 1, 0,
  ];

  static ColorFilter? forMode(String mode) {
    switch (mode) {
      case 'protanopia':
        return ColorFilter.matrix(List<double>.from(_protanopia));
      case 'deuteranopia':
        return ColorFilter.matrix(List<double>.from(_deuteranopia));
      case 'tritanopia':
        return ColorFilter.matrix(List<double>.from(_tritanopia));
      case 'sepia':
        return ColorFilter.matrix(List<double>.from(_sepia));
      default:
        return null;
    }
  }
}
