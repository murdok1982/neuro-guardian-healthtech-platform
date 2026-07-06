import 'dart:async';
import 'package:flutter/material.dart';

class UndoSnackbar {
  static ScaffoldFeatureController<SnackBar, SnackBarClosedReason> show({
    required BuildContext context,
    required String message,
    required VoidCallback onUndo,
    Duration duration = const Duration(seconds: 10),
    String undoLabel = 'Deshacer',
  }) {
    final controller = ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message, style: const TextStyle(fontSize: 16)),
        duration: duration,
        action: SnackBarAction(
          label: undoLabel,
          textColor: Colors.yellow,
          onPressed: onUndo,
        ),
        behavior: SnackBarBehavior.floating,
      ),
    );
    return controller;
  }

  static Future<bool> confirmWithUndo({
    required BuildContext context,
    required String title,
    required String message,
    required String actionLabel,
    Duration undoDuration = const Duration(seconds: 10),
  }) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(title),
        content: Text(message),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Cancelar'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(actionLabel, style: const TextStyle(color: Colors.red)),
          ),
        ],
      ),
    );
    return confirmed ?? false;
  }
}
