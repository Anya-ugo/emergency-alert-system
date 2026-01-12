import 'dart:convert';
import 'package:http/http.dart' as http;
import 'token_storage.dart';

const String _backendBase = 'http://10.0.2.2:8000';

class AlertApi {
  /// Send alert to Django backend using saved token
  static Future<void> sendAlertToBackend({
    required String type,
    double? latitude,
    double? longitude,
    required String message,
  }) async {
    final token = await TokenStorage.getDjangoToken();
    if (token == null || token.isEmpty) {
      throw Exception('Not logged in to Django backend');
    }

    final url = Uri.parse('$_backendBase/api/alerts/');
    
    // Flatten location fields for Django serializer
    final body = {
      'type': type,
      'message': message,
      if (latitude != null) 'latitude': latitude,
      if (longitude != null) 'longitude': longitude,
    };

    print('Sending alert to Django: $url');
    print('Alert payload: ${jsonEncode(body)}');

    final res = await http.post(
      url,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Token $token',
      },
      body: jsonEncode(body),
    );

    print('Alert response status: ${res.statusCode}');
    print('Alert response body: ${res.body}');

    if (res.statusCode < 200 || res.statusCode >= 300) {
      throw Exception('Failed to send alert: ${res.statusCode} ${res.body}');
    }
  }
}
