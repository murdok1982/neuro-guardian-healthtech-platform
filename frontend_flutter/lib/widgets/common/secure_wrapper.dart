import 'package:flutter/material.dart';
import 'package:flutter_windowmanager/flutter_windowmanager.dart';

class SecureWrapper extends StatefulWidget {
  final Widget child;
  const SecureWrapper({required this.child, super.key});

  @override
  State<SecureWrapper> createState() => _SecureWrapperState();
}

class _SecureWrapperState extends State<SecureWrapper> {
  @override
  void initState() {
    super.initState();
    _enableSecure();
  }

  Future<void> _enableSecure() async {
    try {
      await FlutterWindowManager.addFlags(FlutterWindowManager.FLAG_SECURE);
    } catch (_) {}
  }

  @override
  void dispose() {
    _clearFlags();
    super.dispose();
  }

  Future<void> _clearFlags() async {
    try {
      await FlutterWindowManager.clearFlags(FlutterWindowManager.FLAG_SECURE);
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) => widget.child;
}
