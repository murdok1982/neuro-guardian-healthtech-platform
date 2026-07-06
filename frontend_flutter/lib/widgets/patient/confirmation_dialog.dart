import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';

class ConfirmationDialog extends StatefulWidget {
  final String title;
  final String message;
  final IconData icon;
  final String confirmLabel;
  final String cancelLabel;
  final Color? confirmColor;
  final Color? cancelColor;
  final Duration timeout;
  final bool autoConfirm;

  const ConfirmationDialog({
    super.key,
    required this.title,
    required this.message,
    this.icon = Icons.warning_amber_rounded,
    this.confirmLabel = 'Sí',
    this.cancelLabel = 'No',
    this.confirmColor,
    this.cancelColor,
    this.timeout = const Duration(seconds: 30),
    this.autoConfirm = false,
  });

  @override
  State<ConfirmationDialog> createState() => _ConfirmationDialogState();
}

class _ConfirmationDialogState extends State<ConfirmationDialog> {
  Timer? _timer;
  int _secondsLeft = 30;

  @override
  void initState() {
    super.initState();
    _secondsLeft = widget.timeout.inSeconds;
    _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
      setState(() => _secondsLeft--);
      if (_secondsLeft <= 0) {
        _timer?.cancel();
        if (mounted && widget.autoConfirm) {
          Navigator.of(context).pop(true);
        } else if (mounted) {
          Navigator.of(context).pop(false);
        }
      }
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'Diálogo de confirmación: ${widget.title}. ${widget.message}',
      child: Dialog(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(Dimens.borderRadiusCard),
        ),
        child: Padding(
          padding: const EdgeInsets.all(Dimens.paddingCard),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Semantics(
                label: widget.confirmLabel == 'Sí' ? 'Icono de advertencia' : 'Icono de información',
                child: Icon(
                  widget.icon,
                  size: Dimens.giantButtonSize,
                  color: widget.confirmColor ?? AppColors.sosRed,
                ),
              ),
              const SizedBox(height: 16),
              Text(
                widget.title,
                style: Theme.of(context).textTheme.titleLarge,
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 8),
              Semantics(
                label: widget.message,
                child: Text(
                  widget.message,
                  style: Theme.of(context).textTheme.bodyLarge,
                  textAlign: TextAlign.center,
                ),
              ),
              const SizedBox(height: 24),
              Row(
                children: [
                  Expanded(
                    child: Semantics(
                      label: 'Botón: ${widget.cancelLabel}',
                      button: true,
                      child: SizedBox(
                        height: Dimens.buttonHeight,
                        child: ElevatedButton(
                          onPressed: () {
                            HapticFeedback.mediumImpact();
                            _timer?.cancel();
                            Navigator.of(context).pop(false);
                          },
                          style: ElevatedButton.styleFrom(
                            backgroundColor:
                                widget.cancelColor ?? AppColors.okGreen,
                            foregroundColor: Colors.white,
                            shape: RoundedRectangleBorder(
                              borderRadius:
                                  BorderRadius.circular(Dimens.borderRadiusButton),
                            ),
                          ),
                          child: Text(
                            widget.cancelLabel,
                            style: const TextStyle(fontSize: Dimens.fontSizeButton),
                          ),
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Semantics(
                      label: 'Botón: ${widget.confirmLabel}',
                      button: true,
                      child: SizedBox(
                        height: Dimens.buttonHeight,
                        child: ElevatedButton(
                          onPressed: () {
                            HapticFeedback.heavyImpact();
                            _timer?.cancel();
                            Navigator.of(context).pop(true);
                          },
                          style: ElevatedButton.styleFrom(
                            backgroundColor:
                                widget.confirmColor ?? AppColors.sosRed,
                            foregroundColor: Colors.white,
                            shape: RoundedRectangleBorder(
                              borderRadius:
                                  BorderRadius.circular(Dimens.borderRadiusButton),
                            ),
                          ),
                          child: Text(
                            widget.confirmLabel,
                            style: const TextStyle(fontSize: Dimens.fontSizeButton),
                          ),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Text(
                '$_secondsLeft seg',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
