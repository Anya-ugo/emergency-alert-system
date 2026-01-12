import 'package:shared_preferences/shared_preferences.dart';

class TokenStorage {
  static Future<void> saveDjangoToken(String token) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('django_token', token);
  }

  static Future<String?> getDjangoToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('django_token');
  }
}
