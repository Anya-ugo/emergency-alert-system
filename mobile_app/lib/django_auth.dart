import 'dart:convert';
import 'package:http/http.dart' as http;

class DjangoAuth {
  static const String apiBase = 'http://10.0.2.2:8000'; // Android emulator localhost bridge

  // Login to Django and get DRF token
  static Future<String> login(String username, String password) async {
    try {
      final url = Uri.parse('$apiBase/api-token-auth/');
      print('🔐 Django auth URL: $url');
      print('🔐 Attempting login with username: $username');
      
      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'username': username,
          'password': password,
        }),
      ).timeout(
        const Duration(seconds: 15),
        onTimeout: () => throw Exception('Connection timeout - is Django running?'),
      );
      
      print('📡 Django response status: ${response.statusCode}');
      print('📡 Django response body: ${response.body}');
      
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final token = data['token'] as String?;
        if (token != null && token.isNotEmpty) {
          print('✅ Django login successful! Token: ${token.substring(0, 10)}...');
          return token;
        }
        throw Exception('No token in response');
      } else if (response.statusCode == 400) {
        throw Exception('❌ Invalid username or password');
      } else {
        throw Exception('❌ Django login failed: ${response.statusCode}');
      }
    } catch (e) {
      print('❌ Django auth error: $e');
      rethrow;
    }
  }
}
