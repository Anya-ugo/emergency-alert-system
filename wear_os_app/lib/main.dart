
import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';



void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp();
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Wear OS Alerts',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
      ),
      home: const MyHomePage(),
    );
  }
}

class MyHomePage extends StatefulWidget {
  const MyHomePage({super.key});

  @override
  State<MyHomePage> createState() => _MyHomePageState();
}

class _MyHomePageState extends State<MyHomePage> {
  String? _fcmToken;
  String? _authToken; // Set this after login/auth
  List<dynamic> _alerts = [];
  String _notificationMsg = '';

  @override
  void initState() {
    super.initState();
    _initFCM();
  }

  Future<void> _initFCM() async {
    FirebaseMessaging messaging = FirebaseMessaging.instance;
    String? token = await messaging.getToken();
    setState(() {
      _fcmToken = token;
    });

    FirebaseMessaging.onMessage.listen((RemoteMessage message) {
      setState(() {
        _notificationMsg = message.notification?.body ?? 'Received a notification';
      });
    });
  }

  Future<void> _registerDevice() async {
    if (_fcmToken == null || _authToken == null) return;
    try {
      final response = await http.post(
        Uri.parse('http://127.0.0.1:8000/api/wear/register-device/'),
        headers: {
          'Authorization': 'Bearer $_authToken',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'fcm_token': _fcmToken}),
      );
      
      if (response.statusCode == 200) {
        print('Device registered successfully');
      } else {
        print('Failed to register device: ${response.statusCode}');
      }
    } catch (e) {
      print('Error registering device: $e');
    }
  }

  Future<void> _fetchAlerts() async {
    if (_authToken == null) return;
    final response = await http.get(
      Uri.parse('http://127.0.0.1:8000/api/wear/alerts/'),
      headers: {'Authorization': 'Bearer $_authToken'},
    );
    if (response.statusCode == 200) {
      setState(() {
        _alerts = jsonDecode(response.body);
      });
    }
  }

  Future<void> _acknowledgeAlert(String alertId) async {
    if (_authToken == null) return;
    try {
      final response = await http.post(
        Uri.parse('http://127.0.0.1:8000/api/wear/acknowledge/'),
        headers: {
          'Authorization': 'Bearer $_authToken',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'alert_id': alertId}),
      );
      
      if (response.statusCode == 200) {
        print('Alert acknowledged successfully');
        _fetchAlerts(); // Refresh the alerts list
      } else {
        print('Failed to acknowledge alert: ${response.statusCode}');
      }
    } catch (e) {
      print('Error acknowledging alert: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
        title: const Text('Wear OS Alerts'),
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: <Widget>[
            if (_fcmToken != null) Text('FCM Token: ${_fcmToken!.substring(0, 20)}...'),
            if (_notificationMsg.isNotEmpty) Text('Notification: $_notificationMsg'),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                ElevatedButton(
                  onPressed: _registerDevice,
                  child: const Text('Register Device'),
                ),
                ElevatedButton(
                  onPressed: _fetchAlerts,
                  child: const Text('Fetch Alerts'),
                ),
              ],
            ),
            Expanded(
              child: ListView.builder(
                itemCount: _alerts.length,
                itemBuilder: (context, index) {
                  final alert = _alerts[index];
                  return ListTile(
                    title: Text('${alert['type']} - ${alert['message']}'),
                    subtitle: Text('Time: ${alert['timestamp']}'),
                    trailing: alert['acknowledged'] == true
                        ? const Text('Ack', style: TextStyle(color: Colors.green))
                        : ElevatedButton(
                            onPressed: () => _acknowledgeAlert(alert['id'].toString()),
                            child: const Text('Acknowledge'),
                          ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}