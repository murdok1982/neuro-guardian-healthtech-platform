import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../providers/auth_provider.dart';
import '../../router/route_names.dart';
import '../../theme/colors.dart';
import '../../theme/dimens.dart';
import '../../theme/design_system.dart';
import '../../widgets/common/app_loading.dart';

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen>
    with SingleTickerProviderStateMixin {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _obscurePassword = true;
  bool _emailError = false;
  bool _passwordError = false;
  bool _success = false;
  late AnimationController _shakeController;

  @override
  void initState() {
    super.initState();
    _shakeController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 400),
    );
  }

  @override
  void dispose() {
    _shakeController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  Future<void> _handleLogin() async {
    if (!_formKey.currentState!.validate()) {
      _shakeController.forward().then((_) => _shakeController.reverse());
      return;
    }
    HapticFeedback.mediumImpact();
    await ref.read(authProvider.notifier).login(
          _emailController.text.trim(),
          _passwordController.text,
        );
    if (mounted && ref.read(authProvider).status == AuthStatus.authenticated) {
      setState(() => _success = true);
    }
  }

  @override
  Widget build(BuildContext context) {
    final authState = ref.watch(authProvider);
    ref.listen<AuthState>(authProvider, (previous, next) {
      if (next.status == AuthStatus.authenticated) {
        setState(() => _success = true);
        final user = next.user;
        if (user != null) {
          final route = user.isCaregiver
              ? RouteNames.caregiverDashboard
              : RouteNames.patientHome;
          context.go(route);
        }
      }
      if (next.status == AuthStatus.error) {
        setState(() {
          _emailError = true;
          _passwordError = true;
        });
        _shakeController.forward().then((_) => _shakeController.reverse());
      }
    });

    return Scaffold(
      backgroundColor: AppColors.backgroundLight,
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(Dimens.paddingScreen),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const SizedBox(height: 60),
                Semantics(
                  label: 'Logo de NeuroGuardian AI',
                  child: AnimatedSwitcher(
                    duration: DesignSystem.animNormal,
                    child: _success
                        ? const Icon(Icons.check_circle, size: 80, color: AppColors.okGreen)
                        : const Icon(Icons.psychology, size: 80, color: AppColors.primary),
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceLG),
                Semantics(
                  label: 'Pantalla de inicio de sesión',
                  child: Text(
                    _success ? '¡Bienvenido de vuelta!' : 'Iniciar sesión',
                    style: Theme.of(context).textTheme.displayLarge,
                    textAlign: TextAlign.center,
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceXS),
                Text(
                  _success
                      ? 'Redirigiendo...'
                      : 'Accede a tu cuenta de NeuroGuardian',
                  style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                        color: AppColors.textSecondary,
                      ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: DesignSystem.spaceXXL),
                AnimatedBuilder(
                  animation: _shakeController,
                  builder: (context, child) {
                    return Transform.translate(
                      offset: Offset(
                        math.sin(_shakeController.value * 4 * math.pi) * 8,
                        0,
                      ),
                      child: child,
                    );
                  },
                  child: Semantics(
                    label: 'Campo de correo electrónico',
                    child: TextFormField(
                      controller: _emailController,
                      keyboardType: TextInputType.emailAddress,
                      autofillHints: const [AutofillHints.email],
                      decoration: InputDecoration(
                        labelText: 'Correo electrónico',
                        prefixIcon: const Icon(Icons.email),
                        suffixIcon: _emailError && authState.errorMessage != null
                            ? const Icon(Icons.error, color: AppColors.sosRed)
                            : _success
                                ? const Icon(Icons.check_circle, color: AppColors.okGreen)
                                : null,
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
                          borderSide: BorderSide(
                            color: _emailError ? AppColors.sosRed : Colors.grey.shade300,
                          ),
                        ),
                        focusedBorder: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
                          borderSide: BorderSide(
                            color: _emailError ? AppColors.sosRed : AppColors.primary,
                            width: 3,
                          ),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Ingresa tu correo';
                        }
                        if (!value.contains('@')) {
                          return 'Correo inválido';
                        }
                        return null;
                      },
                    ),
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceMD),
                AnimatedBuilder(
                  animation: _shakeController,
                  builder: (context, child) {
                    return Transform.translate(
                      offset: Offset(
                        -math.sin(_shakeController.value * 4 * math.pi) * 5,
                        0,
                      ),
                      child: child,
                    );
                  },
                  child: Semantics(
                    label: 'Campo de contraseña',
                    child: TextFormField(
                      controller: _passwordController,
                      obscureText: _obscurePassword,
                      autofillHints: const [AutofillHints.password],
                      decoration: InputDecoration(
                        labelText: 'Contraseña',
                        prefixIcon: const Icon(Icons.lock),
                        suffixIcon: IconButton(
                          icon: Icon(_obscurePassword
                              ? Icons.visibility
                              : Icons.visibility_off),
                          onPressed: () =>
                              setState(() => _obscurePassword = !_obscurePassword),
                        ),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
                          borderSide: BorderSide(
                            color: _passwordError ? AppColors.sosRed : Colors.grey.shade300,
                          ),
                        ),
                        focusedBorder: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(Dimens.borderRadiusButton),
                          borderSide: BorderSide(
                            color: _passwordError ? AppColors.sosRed : AppColors.primary,
                            width: 3,
                          ),
                        ),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return 'Ingresa tu contraseña';
                        }
                        return null;
                      },
                    ),
                  ),
                ),
                if (authState.status == AuthStatus.error &&
                    authState.errorMessage != null)
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(DesignSystem.spaceMD),
                    decoration: BoxDecoration(
                      color: AppColors.sosRed.withValues(alpha: 0.12),
                      borderRadius: BorderRadius.circular(Dimens.borderRadiusCard),
                      border: Border.all(color: AppColors.sosRed, width: 2),
                    ),
                    child: Row(
                      children: [
                        const Icon(Icons.error, color: AppColors.sosRed, size: 28),
                        const SizedBox(width: DesignSystem.spaceSM),
                        Expanded(
                          child: Text(
                            authState.errorMessage!,
                            style: const TextStyle(
                              color: AppColors.sosRed,
                              fontSize: Dimens.fontSizeBody,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                const SizedBox(height: DesignSystem.spaceXL),
                Semantics(
                  label: authState.status == AuthStatus.loading
                      ? 'Iniciando sesión'
                      : 'Botón: Iniciar sesión',
                  button: true,
                  child: SizedBox(
                    height: Dimens.buttonHeight,
                    child: ElevatedButton(
                      onPressed: authState.status == AuthStatus.loading
                          ? null
                          : _handleLogin,
                      child: authState.status == AuthStatus.loading
                          ? const AppLoading(message: 'Entrando...')
                          : const Text('Iniciar sesión'),
                    ),
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceLG),
                Semantics(
                  label: 'Botón: Ir a registro',
                  button: true,
                  child: TextButton(
                    onPressed: () =>
                        context.push(RouteNames.register),
                    child: const Text(
                      '¿No tienes cuenta? Regístrate',
                      style: TextStyle(fontSize: 16),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
