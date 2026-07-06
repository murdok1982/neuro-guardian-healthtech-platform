import 'dart:io';

import 'package:crypto/crypto.dart';
import 'package:dio/dio.dart';
import 'package:dio/io.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class ApiClient {
  static const String _defaultBaseUrl = String.fromEnvironment(
    'BASE_URL',
    defaultValue: 'http://localhost:8000/api/v1',
  );
  static const String _accessTokenKey = 'access_token';
  static const String _refreshTokenKey = 'refresh_token';
  static const String _pinCertificates = String.fromEnvironment(
    'SSL_CERT_PINS',
    defaultValue: '',
  );

  final Dio dio;
  final FlutterSecureStorage _storage;

  String get baseUrl => dio.options.baseUrl;

  ApiClient({String? baseUrl})
      : _storage = const FlutterSecureStorage(),
        dio = Dio(
          BaseOptions(
            baseUrl: baseUrl ?? _defaultBaseUrl,
            connectTimeout: const Duration(seconds: 10),
            receiveTimeout: const Duration(seconds: 10),
            headers: {'Content-Type': 'application/json'},
          ),
        ) {
    _configureSslPinning();
    dio.interceptors.add(_authInterceptor());
    dio.interceptors.add(_refreshInterceptor());
    dio.interceptors.add(_errorInterceptor());
  }

  void _configureSslPinning() {
    if (_pinCertificates.isEmpty) return;

    final sha = _pinCertificates;
    final adapter = dio.httpClientAdapter;
    if (adapter is IOHttpClientAdapter) {
      adapter.onHttpClientCreate = (HttpClient client) {
        client.badCertificateCallback =
            (X509Certificate cert, String host, int port) {
          final certFingerprint = sha256Fingerprint(cert);
          return certFingerprint == sha;
        };
        return client;
      };
    }
  }

  String? sha256Fingerprint(X509Certificate cert) {
    return sha256Digest(cert);
  }

  String? sha256Digest(X509Certificate cert) {
    final der = cert.der;

    final digest = sha256.convert(der);
    return digest.bytes
        .map((b) => b.toRadixString(16).padLeft(2, '0'))
        .join(':');
  }

  InterceptorsWrapper _authInterceptor() {
    return InterceptorsWrapper(
      onRequest: (options, handler) async {
        final token = await _storage.read(key: _accessTokenKey);
        if (token != null && token.isNotEmpty) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        handler.next(options);
      },
    );
  }

  InterceptorsWrapper _refreshInterceptor() {
    return InterceptorsWrapper(
      onError: (error, handler) async {
        if (error.response?.statusCode == 401) {
          final refreshToken = await _storage.read(key: _refreshTokenKey);
          if (refreshToken != null && refreshToken.isNotEmpty) {
            try {
              final response = await Dio().post(
                '${dio.options.baseUrl}/auth/refresh',
                data: {'refresh_token': refreshToken},
              );
              final newAccessToken = response.data['access_token'] as String;
              await _storage.write(
                  key: _accessTokenKey, value: newAccessToken);
              error.requestOptions.headers['Authorization'] =
                  'Bearer $newAccessToken';
              final retryResponse = await dio.fetch(error.requestOptions);
              handler.resolve(retryResponse);
              return;
            } catch (_) {
              await _storage.deleteAll();
            }
          }
        }
        handler.next(error);
      },
    );
  }

  InterceptorsWrapper _errorInterceptor() {
    return InterceptorsWrapper(
      onError: (error, handler) {
        handler.next(error);
      },
    );
  }

  Future<void> saveTokens(
      String accessToken, String refreshToken) async {
    await _storage.write(key: _accessTokenKey, value: accessToken);
    await _storage.write(key: _refreshTokenKey, value: refreshToken);
  }

  Future<void> clearTokens() async {
    await _storage.deleteAll();
  }
}
