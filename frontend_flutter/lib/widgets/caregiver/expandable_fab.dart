import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../../theme/animations.dart';

class ExpandableFab extends StatefulWidget {
  final VoidCallback onAddPatient;
  final VoidCallback onGeofence;
  final VoidCallback onCall;
  final VoidCallback? onSos;

  const ExpandableFab({
    super.key,
    required this.onAddPatient,
    required this.onGeofence,
    required this.onCall,
    this.onSos,
  });

  @override
  State<ExpandableFab> createState() => _ExpandableFabState();
}

class _ExpandableFabState extends State<ExpandableFab>
    with SingleTickerProviderStateMixin {
  bool _isOpen = false;
  late AnimationController _controller;
  late Animation<double> _expandAnim;
  late Animation<double> _rotateAnim;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: AppAnimations.normal,
    );
    _expandAnim = CurvedAnimation(parent: _controller, curve: Curves.easeOut);
    _rotateAnim = Tween<double>(begin: 0, end: 0.5).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _toggle() {
    setState(() => _isOpen = !_isOpen);
    if (_isOpen) {
      _controller.forward();
    } else {
      _controller.reverse();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (_isOpen) ...[
          if (widget.onSos != null)
            _FabOption(
              icon: Icons.warning,
              label: 'Emergencia',
              onTap: () { _toggle(); widget.onSos!(); },
              anim: _expandAnim,
              delay: 0.15,
              isSos: true,
            ),
          if (widget.onSos != null) const SizedBox(height: 8),
          _FabOption(
            icon: Icons.phone,
            label: 'Llamar',
            onTap: () { _toggle(); widget.onCall(); },
            anim: _expandAnim,
            delay: 0.1,
          ),
          const SizedBox(height: 8),
          _FabOption(
            icon: Icons.map,
            label: 'Geocerca',
            onTap: () { _toggle(); widget.onGeofence(); },
            anim: _expandAnim,
            delay: 0.05,
          ),
          const SizedBox(height: 8),
          _FabOption(
            icon: Icons.person_add,
            label: 'Paciente',
            onTap: () { _toggle(); widget.onAddPatient(); },
            anim: _expandAnim,
            delay: 0.0,
          ),
          const SizedBox(height: 8),
        ],
        FloatingActionButton(
          onPressed: _toggle,
          child: AnimatedBuilder(
            animation: _rotateAnim,
            builder: (context, child) {
              return Transform.rotate(
                angle: _rotateAnim.value * math.pi,
                child: Icon(_isOpen ? Icons.close : Icons.add),
              );
            },
          ),
        ),
      ],
    );
  }
}

class _FabOption extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback onTap;
  final Animation<double> anim;
  final double delay;
  final bool isSos;

  const _FabOption({
    required this.icon,
    required this.label,
    required this.onTap,
    required this.anim,
    required this.delay,
    this.isSos = false,
  });

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: anim,
      builder: (context, child) {
        return Opacity(
          opacity: anim.value,
          child: Transform.scale(
            scale: 0.5 + 0.5 * anim.value,
            child: FloatingActionButton(
              heroTag: label,
              onPressed: onTap,
              tooltip: label,
              backgroundColor: isSos ? const Color(0xFFD32F2F) : null,
              foregroundColor: isSos ? Colors.white : null,
              child: Icon(icon, size: isSos ? 28 : 24),
            ),
          ),
        );
      },
    );
  }
}
