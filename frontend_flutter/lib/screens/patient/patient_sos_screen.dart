import 'dart:async';
import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_tts/flutter_tts.dart';
import '../../providers/auth_provider.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';
import '../../theme/animations.dart';

class PatientSosScreen extends ConsumerStatefulWidget {
  const PatientSosScreen({super.key});

  @override
  ConsumerState<PatientSosScreen> createState() => _PatientSosScreenState();
}

class _PatientSosScreenState extends ConsumerState<PatientSosScreen>
    with SingleTickerProviderStateMixin {
  Timer? _timer;
  Timer? _hapticTimer;
  int _secondsLeft = 10;
  late AnimationController _pulseController;
  late Animation<double> _pulseAnimation;
  late AnimationController _arcController;
  late AnimationController _cancelBounceController;
  final FlutterTts _tts = FlutterTts();
  bool _sending = false;
  bool _sent = false;

  @override
  void initState() {
    super.initState();
    _pulseController = AnimationController(
      vsync: this,
      duration: AppAnimations.extraSlow,
    )..repeat(reverse: true);
    _pulseAnimation = Tween<double>(begin: 1.0, end: 1.12).animate(
      CurvedAnimation(parent: _pulseController, curve: Curves.easeInOut),
    );
    _arcController = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 10),
    )..forward();
    _cancelBounceController = AnimationController(
      vsync: this,
      duration: AppAnimations.normal,
    );
    _startTimer();
    _speakConfirmacion();
  }

  Future<void> _speakConfirmacion() async {
    try {
      await _tts.setLanguage('es-ES');
      await _tts.setSpeechRate(0.5);
      await _tts.speak('¿Estás seguro? Mantén pulsado el botón rojo para enviar ayuda.');
    } catch (_) {}
  }

  void _startTimer() {
    _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
      if (mounted) setState(() => _secondsLeft--);
      if (_secondsLeft <= 0) {
        _timer?.cancel();
        _hapticTimer?.cancel();
        _triggerSos();
      }
    });
    _hapticTimer = Timer.periodic(const Duration(seconds: 2), (timer) {
      HapticFeedback.heavyImpact();
    });
  }

  Future<void> _triggerSos() async {
    if (_sending || _sent) return;
    setState(() => _sending = true);

    HapticFeedback.heavyImpact();
    Future.delayed(const Duration(milliseconds: 100), () => HapticFeedback.heavyImpact());
    Future.delayed(const Duration(milliseconds: 200), () => HapticFeedback.heavyImpact());
    _pulseController.stop();
    _arcController.stop();
    _tts.stop();

    try {
      final client = ref.read(apiClientProvider);
      final auth = ref.read(authProvider);
      await client.dio.post(
        '/patient/sos',
        data: {'patient_id': auth.user?.id},
      );
      setState(() => _sent = true);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text(
              'ALERTA ENVIADA A TU CUIDADOR',
              style: TextStyle(fontSize: 18),
            ),
            backgroundColor: AppColors.sosRed,
            duration: const Duration(seconds: 5),
          ),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text(
              'No se pudo enviar la alerta. Revisa tu conexion.',
              style: TextStyle(fontSize: 18),
            ),
            backgroundColor: AppColors.warningAmber,
            duration: const Duration(seconds: 5),
          ),
        );
      }
    }

    if (mounted) {
      Navigator.of(context).pop();
    }
  }

  void _cancelSos() {
    _cancelBounceController.forward().then((_) {
      _timer?.cancel();
      _hapticTimer?.cancel();
      _pulseController.stop();
      _arcController.stop();
      _tts.stop();
      if (mounted) Navigator.of(context).pop();
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    _hapticTimer?.cancel();
    _pulseController.dispose();
    _arcController.dispose();
    _cancelBounceController.dispose();
    _tts.stop();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.highContrastBg,
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(Dimens.paddingScreen),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Semantics(
                label: 'Icono de emergencia con pulso',
                child: AnimatedBuilder(
                  animation: _pulseAnimation,
                  builder: (context, child) {
                    return Container(
                      width: 120,
                      height: 120,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        boxShadow: [
                          BoxShadow(
                            color: AppColors.sosRed.withValues(alpha: 0.3 * _pulseAnimation.value),
                            blurRadius: 50 * _pulseAnimation.value,
                            spreadRadius: 15 * (_pulseAnimation.value - 1),
                          ),
                        ],
                      ),
                      child: Icon(
                        Icons.warning,
                        size: 120,
                        color: AppColors.sosRed.withValues(alpha: 0.6 + 0.4 * (1 - (_pulseAnimation.value - 1) / 0.12)),
                      ),
                    );
                  },
                ),
              ),
              const SizedBox(height: DesignSystem.spaceXL),
              Semantics(
                label: '¿Necesitas ayuda ahora?',
                child: Text(
                  '¿Necesitas ayuda ahora?',
                  style: Theme.of(context).textTheme.displayLarge?.copyWith(
                        color: AppColors.highContrastText,
                        fontSize: 36,
                      ),
                  textAlign: TextAlign.center,
                ),
              ),
              const SizedBox(height: DesignSystem.spaceMD),
              Text(
                'Se enviará una alerta inmediata a tu cuidador y se registrará la acción.',
                style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                      color: Colors.white70,
                    ),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: DesignSystem.spaceXXL),
              Semantics(
                label: 'Botón de emergencia. Mantén pulsado para enviar alerta',
                button: true,
                child: GestureDetector(
                  onLongPress: _sending ? null : _triggerSos,
                  child: AnimatedBuilder(
                    animation: Listenable.merge([_pulseAnimation, _arcController]),
                    builder: (context, child) {
                      return Transform.scale(
                        scale: _pulseAnimation.value,
                        child: SizedBox(
                          width: 280,
                          height: 280,
                          child: Stack(
                            alignment: Alignment.center,
                            children: [
                              CustomPaint(
                                size: const Size(280, 280),
                                painter: _ArcProgressPainter(
                                  progress: _arcController.value,
                                  color: AppColors.sosRed.withValues(alpha: 0.4),
                                  backgroundColor: Colors.white.withValues(alpha: 0.1),
                                  strokeWidth: 8,
                                ),
                              ),
                              Container(
                                width: 260,
                                height: 260,
                                decoration: BoxDecoration(
                                  color: AppColors.sosRed,
                                  shape: BoxShape.circle,
                                  boxShadow: [
                                    BoxShadow(
                                      color: AppColors.sosRed.withValues(alpha: 0.5),
                                      blurRadius: 30,
                                      spreadRadius: 5,
                                    ),
                                  ],
                                ),
                                child: _sending
                                    ? const Center(
                                        child: SizedBox(
                                          width: 48,
                                          height: 48,
                                          child: CircularProgressIndicator(
                                            color: Colors.white,
                                            strokeWidth: 4,
                                          ),
                                        ),
                                      )
                                    : const Column(
                                        mainAxisAlignment: MainAxisAlignment.center,
                                        children: [
                                          Icon(Icons.warning, size: 80, color: Colors.white),
                                          SizedBox(height: 8),
                                          Text(
                                            'SÍ',
                                            style: TextStyle(
                                              fontSize: 42,
                                              fontWeight: FontWeight.bold,
                                              color: Colors.white,
                                            ),
                                          ),
                                          SizedBox(height: 6),
                                          Text(
                                            'Mantén pulsado',
                                            style: TextStyle(
                                              fontSize: 20,
                                              fontWeight: FontWeight.bold,
                                              color: Colors.white,
                                            ),
                                          ),
                                        ],
                                      ),
                              ),
                            ],
                          ),
                        ),
                      );
                    },
                  ),
                ),
              ),
              const SizedBox(height: DesignSystem.spaceXXL),
              Semantics(
                label: 'Botón: Cancelar alerta de emergencia',
                button: true,
                child: AnimatedBuilder(
                  animation: _cancelBounceController,
                  builder: (context, child) {
                    return Transform.translate(
                      offset: Offset(0, _cancelBounceController.value * 20),
                      child: Opacity(
                        opacity: 1 - _cancelBounceController.value * 0.3,
                        child: SizedBox(
                          width: double.infinity,
                          height: Dimens.buttonHeight,
                          child: ElevatedButton(
                            onPressed: _sending ? null : _cancelSos,
                            style: ElevatedButton.styleFrom(
                              backgroundColor: AppColors.okGreen,
                              foregroundColor: Colors.white,
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
                              ),
                            ),
                            child: const Text(
                              'NO — Cancelar',
                              style: TextStyle(
                                fontSize: Dimens.fontSizeButton,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                          ),
                        ),
                      ),
                    );
                  },
                ),
              ),
              const SizedBox(height: DesignSystem.spaceLG),
              AnimatedBuilder(
                animation: _arcController,
                builder: (context, child) {
                  return Text(
                    'Alerta automática en $_secondsLeft seg',
                    style: TextStyle(
                      fontSize: Dimens.fontSizeBody,
                      color: Colors.white54,
                    ),
                  );
                },
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ArcProgressPainter extends CustomPainter {
  final double progress;
  final Color color;
  final Color backgroundColor;
  final double strokeWidth;

  _ArcProgressPainter({
    required this.progress,
    required this.color,
    required this.backgroundColor,
    this.strokeWidth = 6,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = (size.width - strokeWidth) / 2;

    final bgPaint = Paint()
      ..color = backgroundColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth;

    canvas.drawCircle(center, radius, bgPaint);

    final paint = Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth
      ..strokeCap = StrokeCap.round;

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      -math.pi / 2,
      2 * math.pi * progress,
      false,
      paint,
    );
  }

  @override
  bool shouldRepaint(covariant _ArcProgressPainter oldDelegate) =>
      oldDelegate.progress != progress;
}
