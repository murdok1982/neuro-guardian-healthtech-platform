import '../models/user.dart';
import 'api_client.dart';

class AuthService {
  final ApiClient _client;

  AuthService(this._client);

  Future<String> login(String email, String password) async {
    final response = await _client.dio.post(
      '/auth/login',
      data: {'email': email, 'password': password},
    );
    final accessToken = response.data['access_token'] as String;
    final refreshToken = response.data['refresh_token'] as String;
    await _client.saveTokens(accessToken, refreshToken);
    return accessToken;
  }

  Future<String> register({
    required String email,
    required String password,
    required String fullName,
    required bool isCaregiver,
  }) async {
    final response = await _client.dio.post(
      '/auth/register',
      data: {
        'email': email,
        'password': password,
        'full_name': fullName,
        'is_caregiver': isCaregiver,
      },
    );
    final accessToken = response.data['access_token'] as String;
    final refreshToken = response.data['refresh_token'] as String;
    await _client.saveTokens(accessToken, refreshToken);
    return accessToken;
  }

  Future<String> refreshToken(String refreshToken) async {
    final response = await _client.dio.post(
      '/auth/refresh',
      data: {'refresh_token': refreshToken},
    );
    final newAccessToken = response.data['access_token'] as String;
    final newRefreshToken = response.data['refresh_token'] as String;
    await _client.saveTokens(newAccessToken, newRefreshToken);
    return newAccessToken;
  }

  Future<User> getMe() async {
    final response = await _client.dio.get('/auth/me');
    return User.fromJson(response.data as Map<String, dynamic>);
  }

  Future<void> logout() async {
    await _client.clearTokens();
  }
}
