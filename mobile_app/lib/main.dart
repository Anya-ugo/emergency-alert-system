import 'package:firebase_auth/firebase_auth.dart';
import 'package:google_sign_in/google_sign_in.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:geolocator/geolocator.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'firebase_options.dart';
import 'alert_api.dart';
import 'django_auth.dart';
import 'services/token_manager.dart';
import 'services/permission_manager.dart';
import 'services/sync_manager.dart';
import 'package:flutter/material.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  
  // Request permissions early
  await PermissionManager.requestAllPermissions();
  
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Emergency Alert System',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
      ),
      home: const AuthGate(),
    );
  }
}

class AuthGate extends StatefulWidget {
  const AuthGate({super.key});

  @override
  State<AuthGate> createState() => _AuthGateState();
}

class _AuthGateState extends State<AuthGate> {
  User? user;
  String? _username;
  String? _password;

  @override
  void initState() {
    super.initState();
    user = FirebaseAuth.instance.currentUser;
    FirebaseAuth.instance.authStateChanges().listen((u) {
      setState(() => user = u);
      if (u != null && _username != null && _password != null) {
        _syncPendingAlerts();
      }
    });
    _initFirebaseMessaging();
  }

  Future<void> _initFirebaseMessaging() async {
    try {
      final messaging = FirebaseMessaging.instance;
      await messaging.requestPermission();
      final token = await messaging.getToken();
      print('FCM Token: $token');
    } catch (e) {
      print('Error initializing Firebase Messaging: $e');
    }
  }

  Future<void> _syncPendingAlerts() async {
    if (_username != null && _password != null) {
      await SyncManager.syncPendingAlerts(_username!, _password!);
    }
  }

  String _extractUsername(String email) {
    final parts = email.split('@');
    return parts[0]; // e.g., 'student1@school.local' → 'student1'
  }

  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();

  String? _signInError;
  String? _signUpError;
  bool _showSignUp = false;

  Future<void> _signUpWithEmailPassword() async {
    setState(() => _signUpError = null);
    try {
      final email = _emailController.text.trim();
      final password = _passwordController.text.trim();

      final userCredential = await FirebaseAuth.instance.createUserWithEmailAndPassword(
        email: email,
        password: password,
      );

      // Store in Firestore
      await FirebaseFirestore.instance.collection('users').doc(userCredential.user!.uid).set({
        'email': email,
        'createdAt': FieldValue.serverTimestamp(),
      });

      // Django login (user must pre-exist in Django)
      final username = _extractUsername(email);
      try {
        final djangoToken = await DjangoAuth.login(username, password);
        await TokenManager.saveDjangoToken(djangoToken);
        _username = username;
        _password = password;
        print('Successfully logged into Django backend: $username');
      } catch (e) {
        print('Django login failed: $e');
        setState(() => _signUpError = 'Backend login failed. Contact admin.');
        return;
      }
    } on FirebaseAuthException catch (e) {
      setState(() => _signUpError = _getFirebaseError(e.code));
    } catch (e) {
      setState(() => _signUpError = 'Sign up failed: ${e.toString()}');
    }
  }

  Future<void> _signInWithEmailPassword() async {
    setState(() => _signInError = null);
    try {
      final email = _emailController.text.trim();
      final password = _passwordController.text.trim();

      await FirebaseAuth.instance.signInWithEmailAndPassword(
        email: email,
        password: password,
      );

      final username = _extractUsername(email);
      try {
        final djangoToken = await DjangoAuth.login(username, password);
        await TokenManager.saveDjangoToken(djangoToken);
        _username = username;
        _password = password;
        print('Successfully logged into Django backend: $username');
        
        // Sync any pending alerts
        await _syncPendingAlerts();
      } catch (e) {
        print('Django login failed: $e');
        setState(() => _signInError = 'Backend login failed. Try again.');
      }
    } on FirebaseAuthException catch (e) {
      setState(() => _signInError = _getFirebaseError(e.code));
    } catch (e) {
      setState(() => _signInError = 'Sign in failed: ${e.toString()}');
    }
  }

  String _getFirebaseError(String code) {
    switch (code) {
      case 'email-already-in-use': return 'Email already in use.';
      case 'invalid-email': return 'Invalid email address.';
      case 'weak-password': return 'Password too weak.';
      case 'user-not-found': return 'No user found for that email.';
      case 'wrong-password': return 'Incorrect password.';
      default: return 'Authentication failed.';
    }
  }

  final bool _isHoveringSignIn = false;
  final bool _isHoveringToggle = false;

  @override
  Widget build(BuildContext context) {
    if (user == null) {
      return Scaffold(
        appBar: AppBar(title: Text(_showSignUp ? 'Sign Up' : 'Sign In')),
        body: Center(
          child: SingleChildScrollView(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 400),
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    TextField(
                      controller: _emailController,
                      decoration: const InputDecoration(
                        labelText: 'Email',
                        border: OutlineInputBorder(),
                      ),
                      keyboardType: TextInputType.emailAddress,
                    ),
                    const SizedBox(height: 16),
                    TextField(
                      controller: _passwordController,
                      decoration: const InputDecoration(
                        labelText: 'Password',
                        border: OutlineInputBorder(),
                      ),
                      obscureText: true,
                    ),
                    const SizedBox(height: 12),
                    if (!_showSignUp && _signInError != null)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 8.0),
                        child: Text(_signInError!, style: const TextStyle(color: Colors.red, fontWeight: FontWeight.bold)),
                      ),
                    if (_showSignUp && _signUpError != null)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 8.0),
                        child: Text(_signUpError!, style: const TextStyle(color: Colors.red, fontWeight: FontWeight.bold)),
                      ),
                    ElevatedButton(
                      onPressed: _showSignUp ? _signUpWithEmailPassword : _signInWithEmailPassword,
                      child: Text(_showSignUp ? 'Sign Up' : 'Sign In'),
                    ),
                    const SizedBox(height: 16),
                    GestureDetector(
                      onTap: () {
                        setState(() {
                          _showSignUp = !_showSignUp;
                          _signInError = null;
                          _signUpError = null;
                        });
                      },
                      child: Text(
                        _showSignUp ? 'Already have an account? Sign in' : "Don't have an account? Sign up",
                        textAlign: TextAlign.center,
                        style: const TextStyle(color: Colors.blue, decoration: TextDecoration.underline),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      );
    } else {
      return MyHomePage(title: 'Emergency Alert System', username: _username, password: _password);
    }
  }
}

class MyHomePage extends StatefulWidget {
  final String title;
  final String? username;
  final String? password;

  const MyHomePage({super.key, required this.title, this.username, this.password});

  @override
  State<MyHomePage> createState() => _MyHomePageState();
}

class _MyHomePageState extends State<MyHomePage> {
  final Map<String, bool> _tileHoverStates = {};

  String _getAlertMessage(String type) {
    const messages = {
      // Emergency
      'SOS': 'Emergency assistance needed immediately!',
      
      // Physical needs
      'Pain': 'Experiencing pain and need help.',
      'Bathroom': 'Need assistance getting to the bathroom.',
      'Thirsty': 'Need water or a drink.',
      'Hungry': 'Need food or snack.',
      'Tired': 'Feeling tired and need to rest.',
      
      // Emotional/sensory
      'Scared': 'Feeling scared or anxious.',
      'Sick': 'Feeling unwell or nauseous.',
      
      // Communication
      'Help': 'Need help with something.',
      'Question': 'Have a question or need clarification.',
      
      // Social
      'Break': 'Need a break or rest period.',
      
      // Sensory (especially for non-verbal/autism spectrum)
      'Uncomfortable': 'Something is uncomfortable (clothes, position, etc.).',
      
      // Medical

    };
    return messages[type] ?? 'Emergency alert sent from mobile app.';
  }

  void _sendAlert(BuildContext context, String type) async {
    final user = FirebaseAuth.instance.currentUser;
    if (user == null) {
      _showSnackBar(context, 'You must be signed in to send alerts.', isError: true);
      return;
    }

    // Get location
    final position = await PermissionManager.getLocationSafe();

    try {
      // Send to Firebase
      await FirebaseFirestore.instance.collection('alerts').add({
        'userId': user.uid,
        'type': type,
        'timestamp': FieldValue.serverTimestamp(),
        'location': position != null ? {
          'latitude': position.latitude,
          'longitude': position.longitude,
        } : null,
      });

      // Send to Django backend
      final alertMessage = _getAlertMessage(type);
      try {
        await AlertApi.sendAlertToBackend(
          type: type,
          latitude: position?.latitude,
          longitude: position?.longitude,
          message: alertMessage,
        );
        _showSnackBar(context, 'Alert sent successfully!', isError: false);
      } catch (e) {
        // Queue for retry if backend fails
        print('Backend alert failed: $e. Queueing for retry...');
        await SyncManager.queueAlertForRetry(
          userId: user.uid,
          type: type,
          message: alertMessage,
          latitude: position?.latitude,
          longitude: position?.longitude,
        );
        _showSnackBar(context, 'Alert queued. Will send when connected.', isError: false);
      }
    } catch (e) {
      _showSnackBar(context, 'Failed to send alert: ${e.toString()}', isError: true);
    }
  }

  void _showSnackBar(BuildContext context, String message, {required bool isError}) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message, style: const TextStyle(fontWeight: FontWeight.bold)),
        backgroundColor: isError ? Colors.red : Colors.green,
        duration: const Duration(seconds: 4),
      ),
    );
  }

  Widget _buildTile({
    required String label,
    required Color color,
    required IconData icon,
    required BuildContext context,
    bool large = false,
  }) {
    final isHovered = _tileHoverStates[label] ?? false;
    return MouseRegion(
      cursor: SystemMouseCursors.click,
      onEnter: (_) => setState(() => _tileHoverStates[label] = true),
      onExit: (_) => setState(() => _tileHoverStates[label] = false),
      child: GestureDetector(
        onTap: () => _sendAlert(context, label),
        child: AnimatedScale(
          scale: isHovered ? 1.10 : 1.0,
          duration: const Duration(milliseconds: 120),
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 180),
            width: large ? 140 : 110,
            height: large ? 140 : 110,
            decoration: BoxDecoration(
              color: isHovered ? color.withOpacity(0.80) : color,
              borderRadius: BorderRadius.circular(24),
              boxShadow: [
                BoxShadow(color: Colors.black26, blurRadius: 8, offset: const Offset(0, 4)),
                if (isHovered) BoxShadow(color: Colors.white.withOpacity(0.22), blurRadius: 22),
              ],
            ),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(icon, size: large ? 48 : 36, color: Colors.white),
                const SizedBox(height: 12),
                Text(label, style: TextStyle(color: Colors.white, fontSize: large ? 28 : 20, fontWeight: FontWeight.bold)),
              ],
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final user = FirebaseAuth.instance.currentUser;
    return Scaffold(
      appBar: AppBar(
        backgroundColor: Colors.red[700],
        title: Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(widget.title),
                if (user != null) Text(user.email ?? '', style: const TextStyle(fontSize: 14, color: Colors.white70)),
              ],
            ),
            IconButton(
              icon: const Icon(Icons.logout),
              tooltip: 'Logout',
              onPressed: () async {
                await FirebaseAuth.instance.signOut();
                await TokenManager.removeDjangoToken();
              },
            ),
          ],
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            // Emergency - always visible at top
            _buildTile(label: 'SOS', color: Colors.red, icon: Icons.warning, context: context, large: true),
            const SizedBox(height: 24),
            
            // Physical Needs
            const Text('Physical Needs', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              alignment: WrapAlignment.center,
              children: [
                _buildTile(label: 'Pain', color: Colors.orange, icon: Icons.healing, context: context),
                _buildTile(label: 'Bathroom', color: Colors.blue, icon: Icons.wc, context: context),
                _buildTile(label: 'Thirsty', color: Colors.lightBlue, icon: Icons.water_drop, context: context),
                _buildTile(label: 'Hungry', color: Colors.brown, icon: Icons.restaurant, context: context),
                _buildTile(label: 'Tired', color: Colors.purple, icon: Icons.bedtime, context: context),
              ],
            ),
            const SizedBox(height: 24),
            
            // Emotional/Sensory
            const Text('How I Feel', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              alignment: WrapAlignment.center,
              children: [
                _buildTile(label: 'Upset', color: Colors.deepOrange, icon: Icons.sentiment_dissatisfied, context: context),
                _buildTile(label: 'Scared', color: Colors.red[900]!, icon: Icons.psychology, context: context),
                _buildTile(label: 'Sick', color: Colors.pink, icon: Icons.sick, context: context),
              ],
            ),
            const SizedBox(height: 24),
            
            // Communication
            const Text('I Need', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              alignment: WrapAlignment.center,
              children: [
                _buildTile(label: 'Help', color: Colors.teal, icon: Icons.support_agent, context: context),
                _buildTile(label: 'Question', color: Colors.cyan, icon: Icons.question_mark, context: context),
                _buildTile(label: 'Break', color: Colors.green, icon: Icons.coffee, context: context),
              ],
            ),
            const SizedBox(height: 24),
            
            // Sensory (especially for non-verbal)
            const Text('My Environment', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              alignment: WrapAlignment.center,
              children: [
                _buildTile(label: 'Uncomfortable', color: Colors.grey, icon: Icons.sentiment_neutral, context: context),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
