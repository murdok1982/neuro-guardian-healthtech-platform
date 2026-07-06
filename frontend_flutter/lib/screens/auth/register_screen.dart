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

class RegisterScreen extends ConsumerStatefulWidget {
  final bool? initialIsCaregiver;
  const RegisterScreen({super.key, this.initialIsCaregiver});

  @override
  ConsumerState<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends ConsumerState<RegisterScreen> {
  final _formKey = GlobalKey<FormState>();
  final _nameController = TextEditingController();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();
  bool _isCaregiver = false;
  bool _obscurePassword = true;
  bool _obscureConfirm = true;

  @override
  void dispose() {
    _nameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    super.dispose();
  }

  double _passwordStrength(String password) {
    if (password.isEmpty) return 0;
    double score = 0;
    if (password.length >= 6) score += 0.2;
    if (password.length >= 10) score += 0.2;
    if (password.contains(RegExp(r'[A-Z]'))) score += 0.2;
    if (password.contains(RegExp(r'[0-9]'))) score += 0.2;
    if (password.contains(RegExp(r'[!@#$%^&*(),.?":{}|<>]'))) score += 0.2;
    return score.clamp(0.0, 1.0);
  }

  Color _strengthColor(double strength) {
    if (strength < 0.3) return AppColors.sosRed;
    if (strength < 0.6) return AppColors.warningAmber;
    if (strength < 0.8) return AppColors.okGreen;
    return const Color(0xFF00C853);
  }

  String _strengthLabel(double strength) {
    if (strength < 0.3) return 'Débil';
    if (strength < 0.6) return 'Media';
    if (strength < 0.8) return 'Fuerte';
    return 'Muy fuerte';
  }

  Future<void> _handleRegister() async {
    if (!_formKey.currentState!.validate()) return;
    HapticFeedback.mediumImpact();
    await ref.read(authProvider.notifier).register(
          email: _emailController.text.trim(),
          password: _passwordController.text,
          fullName: _nameController.text.trim(),
          isCaregiver: _isCaregiver,
        );
  }

  @override
  Widget build(BuildContext context) {
    final authState = ref.watch(authProvider);
    final passwordStrength = _passwordStrength(_passwordController.text);
    final routeArgs = ModalRoute.of(context)?.settings.arguments;
    if (routeArgs is bool && _isCaregiver != routeArgs) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) setState(() => _isCaregiver = routeArgs);
      });
    }
    ref.listen<AuthState>(authProvider, (previous, next) {
      if (next.status == AuthStatus.authenticated) {
        final user = next.user;
        if (user != null) {
          final route = user.isCaregiver
              ? RouteNames.caregiverDashboard
              : RouteNames.patientHome;
          context.go(route);
        }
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
                const SizedBox(height: 40),
                Semantics(
                  label: 'Icono de registro',
                  child: Icon(
                    Icons.person_add,
                    size: 64,
                    color: AppColors.primary,
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceMD),
                Semantics(
                  label: 'Pantalla de crear cuenta',
                  child: Text(
                    'Crear cuenta',
                    style: Theme.of(context).textTheme.displayLarge,
                    textAlign: TextAlign.center,
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceXL),
                Semantics(
                  label: 'Campo de nombre completo',
                  child: TextFormField(
                    controller: _nameController,
                    textCapitalization: TextCapitalization.words,
                    decoration: const InputDecoration(
                      labelText: 'Nombre completo',
                      prefixIcon: Icon(Icons.person),
                      border: OutlineInputBorder(),
                    ),
                    validator: (value) {
                      if (value == null || value.trim().isEmpty) {
                        return 'Ingresa tu nombre';
                      }
                      return null;
                    },
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceMD),
                Semantics(
                  label: 'Campo de correo electrónico',
                  child: TextFormField(
                    controller: _emailController,
                    keyboardType: TextInputType.emailAddress,
                    decoration: const InputDecoration(
                      labelText: 'Correo electrónico',
                      prefixIcon: Icon(Icons.email),
                      border: OutlineInputBorder(),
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
                const SizedBox(height: DesignSystem.spaceMD),
                Semantics(
                  label: 'Campo de contraseña',
                  child: TextFormField(
                    controller: _passwordController,
                    obscureText: _obscurePassword,
                    onChanged: (_) => setState(() {}),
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
                      border: const OutlineInputBorder(),
                    ),
                    validator: (value) {
                      if (value == null || value.isEmpty) {
                        return 'Ingresa una contraseña';
                      }
                      if (value.length < 6) {
                        return 'Mínimo 6 caracteres';
                      }
                      return null;
                    },
                  ),
                ),
                if (_passwordController.text.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.only(top: DesignSystem.spaceXS),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        ClipRRect(
                          borderRadius: BorderRadius.circular(4),
                          child: LinearProgressIndicator(
                            value: passwordStrength,
                            backgroundColor: Colors.grey.shade200,
                            valueColor: AlwaysStoppedAnimation<Color>(
                              _strengthColor(passwordStrength),
                            ),
                            minHeight: 4,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          'Fortaleza: ${_strengthLabel(passwordStrength)}',
                          style: TextStyle(
                            fontSize: 12,
                            color: _strengthColor(passwordStrength),
                          ),
                        ),
                      ],
                    ),
                  ),
                const SizedBox(height: DesignSystem.spaceMD),
                Semantics(
                  label: 'Campo de confirmar contraseña',
                  child: TextFormField(
                    controller: _confirmPasswordController,
                    obscureText: _obscureConfirm,
                    decoration: InputDecoration(
                      labelText: 'Confirmar contraseña',
                      prefixIcon: const Icon(Icons.lock),
                      suffixIcon: IconButton(
                        icon: Icon(_obscureConfirm
                            ? Icons.visibility
                            : Icons.visibility_off),
                        onPressed: () =>
                            setState(() => _obscureConfirm = !_obscureConfirm),
                      ),
                      border: const OutlineInputBorder(),
                    ),
                    validator: (value) {
                      if (value != _passwordController.text) {
                        return 'Las contraseñas no coinciden';
                      }
                      return null;
                    },
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceLG),
                Text(
                  'Eres:',
                  style: Theme.of(context).textTheme.bodyLarge,
                ),
                const SizedBox(height: DesignSystem.spaceXS),
                Row(
                  children: [
                    Expanded(
                      child: Semantics(
                        label: _isCaregiver ? 'Rol paciente, no seleccionado' : 'Rol paciente, seleccionado',
                        button: true,
                        child: _RoleCard(
                          icon: Icons.person,
                          label: 'Paciente',
                          isSelected: !_isCaregiver,
                          onTap: () => setState(() => _isCaregiver = false),
                        ),
                      ),
                    ),
                    const SizedBox(width: DesignSystem.spaceMD),
                    Expanded(
                      child: Semantics(
                        label: _isCaregiver ? 'Rol cuidador, seleccionado' : 'Rol cuidador, no seleccionado',
                        button: true,
                        child: _RoleCard(
                          icon: Icons.shield,
                          label: 'Cuidador',
                          isSelected: _isCaregiver,
                          onTap: () => setState(() => _isCaregiver = true),
                        ),
                      ),
                    ),
                  ],
                ),
                if (authState.status == AuthStatus.error &&
                    authState.errorMessage != null)
                  Padding(
                    padding: const EdgeInsets.only(top: DesignSystem.spaceMD),
                    child: Text(
                      authState.errorMessage!,
                      style: const TextStyle(
                        color: AppColors.sosRed,
                        fontSize: Dimens.fontSizeSmall,
                      ),
                      textAlign: TextAlign.center,
                    ),
                  ),
                const SizedBox(height: DesignSystem.spaceXL),
                Semantics(
                  label: authState.status == AuthStatus.loading
                      ? 'Creando cuenta'
                      : 'Botón: Crear cuenta',
                  button: true,
                  child: SizedBox(
                    height: Dimens.buttonHeight,
                    child: ElevatedButton(
                      onPressed: authState.status == AuthStatus.loading
                          ? null
                          : _handleRegister,
                      child: authState.status == AuthStatus.loading
                          ? const AppLoading(message: 'Creando cuenta...')
                          : const Text('Crear cuenta'),
                    ),
                  ),
                ),
                const SizedBox(height: DesignSystem.spaceLG),
                Semantics(
                  label: 'Botón: Ir a inicio de sesión',
                  button: true,
                  child: TextButton(
                    onPressed: () => context.push(
                        RouteNames.login),
                    child: const Text(
                      '¿Ya tienes cuenta? Inicia sesión',
                      style: TextStyle(fontSize: 16),
                    ),
                  ),
                ),
                const SizedBox(height: 40),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _RoleCard extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool isSelected;
  final VoidCallback onTap;

  const _RoleCard({
    required this.icon,
    required this.label,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: DesignSystem.animNormal,
        padding: const EdgeInsets.symmetric(vertical: 20),
        decoration: BoxDecoration(
          color: isSelected ? AppColors.primary : Colors.white,
          borderRadius: BorderRadius.circular(Dimens.borderRadiusCard),
          border: Border.all(
            color: isSelected ? AppColors.primary : Colors.grey.shade300,
            width: 2,
          ),
          boxShadow: isSelected ? DesignSystem.elevation3 : null,
        ),
        child: Column(
          children: [
            Icon(
              icon,
              size: 40,
              color: isSelected ? Colors.white : AppColors.textPrimary,
            ),
            const SizedBox(height: 8),
            Text(
              label,
              style: TextStyle(
                fontSize: Dimens.fontSizeBody,
                fontWeight: FontWeight.w600,
                color: isSelected ? Colors.white : AppColors.textPrimary,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
