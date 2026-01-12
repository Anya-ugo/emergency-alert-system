import 'package:shared_preferences/shared_preferences.dart';
import '../django_auth.dart';

class TokenManager {
  static const String _tokenKey = 'django_token';
  static const String _expiryKey = 'django_token_expiry';
  static const Duration _refreshBuffer = Duration(minutes: 5);

  static Future<String?> getValidToken(String username, String password) async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString(_tokenKey);
    final expiryStr = prefs.getString(_expiryKey);

    if (token == null) return null;

    if (expiryStr != null) {
      final expiry = DateTime.parse(expiryStr);
      if (DateTime.now().isBefore(expiry.subtract(_refreshBuffer))) {
        return token;
      }
    }

    try {
      print('Token expiring, refreshing...');
      final newToken = await DjangoAuth.login(username, password);
      await saveDjangoToken(newToken);
      return newToken;
    } catch (e) {
      print('Token refresh failed: $e');
      return null;
    }
  }

  static Future<void> saveDjangoToken(String token, {Duration ttl = const Duration(hours: 24)}) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_tokenKey, token);
    final expiry = DateTime.now().add(ttl);
    await prefs.setString(_expiryKey, expiry.toIso8601String());
    print('Token saved with expiry: ${expiry.toIso8601String()}');
  }

  static Future<String?> getDjangoToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_tokenKey);
  }

  static Future<void> removeDjangoToken() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_tokenKey);
    await prefs.remove(_expiryKey);
  }
}