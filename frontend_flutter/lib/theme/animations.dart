import 'package:flutter/widgets.dart';

class AppAnimations {
  AppAnimations._();

  static const Duration quick = Duration(milliseconds: 150);
  static const Duration normal = Duration(milliseconds: 300);
  static const Duration slow = Duration(milliseconds: 500);
  static const Duration extraSlow = Duration(milliseconds: 800);

  static const Curve standard = Curves.easeInOut;
  static const Curve decelerate = Curves.decelerate;
  static const Curve accelerate = Curves.easeIn;
  static const Curve emphasize = Curves.easeInOutCubic;
  static const Curve spring = Curves.elasticOut;
  static const Curve bounce = Curves.bounceOut;

  static Tween<Offset> slideUpTween = Tween<Offset>(
    begin: const Offset(0, 0.3),
    end: Offset.zero,
  );

  static Tween<double> scaleInTween = Tween<double>(
    begin: 0.9,
    end: 1.0,
  );

  static Tween<double> fadeInTween = Tween<double>(
    begin: 0,
    end: 1,
  );

  static Widget fadeIn({
    required AnimationController controller,
    required Widget child,
  }) {
    return FadeTransition(
      opacity: fadeInTween.animate(
        CurvedAnimation(parent: controller, curve: standard),
      ),
      child: child,
    );
  }

  static Widget slideUp({
    required AnimationController controller,
    required Widget child,
  }) {
    return SlideTransition(
      position: slideUpTween.animate(
        CurvedAnimation(parent: controller, curve: decelerate),
      ),
      child: FadeTransition(
        opacity: fadeInTween.animate(
          CurvedAnimation(parent: controller, curve: standard),
        ),
        child: child,
      ),
    );
  }

  static Widget scaleIn({
    required AnimationController controller,
    required Widget child,
  }) {
    return ScaleTransition(
      scale: scaleInTween.animate(
        CurvedAnimation(parent: controller, curve: emphasize),
      ),
      child: FadeTransition(
        opacity: fadeInTween.animate(
          CurvedAnimation(parent: controller, curve: standard),
        ),
        child: child,
      ),
    );
  }
}

class HeroTags {
  HeroTags._();

  static const String patientAvatar = 'patient_avatar';
  static const String sosButton = 'sos_button';
  static const String medicationIcon = 'medication_icon';
  static const String clockDisplay = 'clock_display';
  static const String caregiverAvatar = 'caregiver_avatar';
  static const String alertBadge = 'alert_badge';
}
