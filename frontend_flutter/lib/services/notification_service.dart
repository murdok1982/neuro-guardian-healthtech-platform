import 'dart:developer' as developer;
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/material.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'api_client.dart';

class NotificationService {
  static final NotificationService instance = NotificationService._();
  final GlobalKey<NavigatorState> navigatorKey;
  final FlutterLocalNotificationsPlugin _localNotifications =
      FlutterLocalNotificationsPlugin();
  ApiClient? _apiClient;
  bool _initialized = false;

  NotificationService._({GlobalKey<NavigatorState>? navigatorKey})
      : navigatorKey = navigatorKey ?? GlobalKey<NavigatorState>();

  void setApiClient(ApiClient client) {
    _apiClient = client;
  }

  Future<void> initialize() async {
    if (_initialized) return;
    await Firebase.initializeApp();
    await _initLocalNotifications();
    await requestPermission();
    final token = await getToken();
    if (token != null) {
      _sendTokenToServer(token);
    }
    _setupForegroundHandler();
    _setupBackgroundHandler();
    _setupTokenRefresh();
    _initialized = true;
  }

  Future<void> _initLocalNotifications() async {
    const androidSettings =
        AndroidInitializationSettings('@mipmap/ic_launcher');
    const iosSettings = DarwinInitializationSettings(
      requestAlertPermission: false,
      requestBadgePermission: false,
      requestSoundPermission: false,
    );
    const settings = InitializationSettings(
      android: androidSettings,
      iOS: iosSettings,
    );
    await _localNotifications.initialize(
      settings,
      onDidReceiveNotificationResponse: (response) async {
        final payload = response.payload;
        if (payload != null && payload.isNotEmpty) {
          await _handleNavigationFromPayload(payload);
        }
      },
    );
  }

  Future<void> _handleNavigationFromPayload(String payload) async {
    final route = payload;
    if (route.isNotEmpty &&
        navigatorKey.currentContext != null &&
        _routeExists(route)) {
      Navigator.of(navigatorKey.currentContext!).pushNamed(route);
    }
  }

  bool _routeExists(String route) {
    return route.startsWith('/');
  }

  Future<void> requestPermission() async {
    final settings = await _messaging.requestPermission(
      alert: true,
      badge: true,
      sound: true,
      announcement: true,
      criticalAlert: true,
    );
    if (settings.authorizationStatus != AuthorizationStatus.authorized) {
      developer.log('Notificaciones no autorizadas', name: 'NotificationService');
    }
  }

  final FirebaseMessaging _messaging = FirebaseMessaging.instance;

  Future<String?> getToken() async {
    try {
      return await _messaging.getToken();
    } catch (_) {
      return null;
    }
  }

  void _sendTokenToServer(String token) {
    _apiClient?.dio.post(
      '/notifications/register',
      data: {'fcm_token': token, 'platform': 'mobile'},
    ).then((_) {}).catchError((_) {});
  }

  void _setupForegroundHandler() {
    FirebaseMessaging.onMessage.listen((RemoteMessage message) {
      final notification = message.notification;
      if (notification != null) {
        _showLocalNotification(
          title: notification.title ?? '',
          body: notification.body ?? '',
          data: message.data,
        );
      }
    });

    FirebaseMessaging.onMessageOpenedApp.listen(_handleNotificationTap);
  }

  void _setupBackgroundHandler() {
    FirebaseMessaging.onBackgroundMessage(_backgroundHandler);
  }

  void _handleNotificationTap(RemoteMessage message) async {
    final data = message.data;
    final route = data['route'];
    if (route != null &&
        route is String &&
        route.isNotEmpty &&
        navigatorKey.currentContext != null &&
        _routeExists(route)) {
      Navigator.of(navigatorKey.currentContext!).pushNamed(route);
    }
  }

  void _setupTokenRefresh() {
    _messaging.onTokenRefresh.listen((token) {
      _sendTokenToServer(token);
    });
  }

  void _showLocalNotification({
    required String title,
    required String body,
    Map<String, dynamic>? data,
  }) {
    final androidDetails = AndroidNotificationDetails(
      'neuroguardian_alerts',
      'Alertas NeuroGuardian',
      channelDescription: 'Alertas del cuidador y recordatorios',
      importance: Importance.high,
      priority: Priority.high,
    );
    const iosDetails = DarwinNotificationDetails();
    final details = NotificationDetails(
      android: androidDetails,
      iOS: iosDetails,
    );
    _localNotifications.show(
      DateTime.now().millisecondsSinceEpoch ~/ 1000,
      title,
      body,
      details,
      payload: data?['route'],
    );
  }

  Future<void> showLocalNotification({
    required String title,
    required String body,
  }) async {
    _showLocalNotification(title: title, body: body);
  }
}

@pragma('vm:entry-point')
Future<void> _backgroundHandler(RemoteMessage message) async {
  developer.log('Notificación en background: ${message.messageId}',
      name: 'NotificationService');
}
