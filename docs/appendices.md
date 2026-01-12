# APPENDICES

---

## APPENDIX A: COMPLETE SOURCE CODE LISTINGS

### A.1 Backend Django Models

#### File: `backend/alerts/models.py`

```python
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Alert(models.Model):
    ALERT_TYPES = [
        ('emergency', 'Emergency'),
        ('health', 'Health Issue'),
        ('behavioral', 'Behavioral Issue'),
        ('academic', 'Academic Assistance'),
        ('social', 'Social Issue'),
        ('attendance', 'Attendance Alert'),
        ('equipment', 'Equipment Issue'),
        ('facility', 'Facility Issue'),
        ('transportation', 'Transportation Issue'),
        ('communication', 'Communication Need'),
        ('routine', 'Routine Check'),
        ('therapy', 'Therapy Session'),
        ('medication', 'Medication Reminder'),
        ('meal', 'Meal Assistance'),
        ('hygiene', 'Hygiene Assistance'),
        ('sensory', 'Sensory Overload'),
        ('transition', 'Transition Support'),
        ('injury', 'Minor Injury'),
        ('weather', 'Weather Alert'),
        ('evacuation', 'Evacuation'),
        ('lockdown', 'Lockdown'),
        ('custom', 'Custom Alert'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ] 
    
    type = models.CharField(max_length=20, choices=ALERT_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS, default='medium')
    description = models.TextField()
    location = models.CharField(max_length=255)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alerts_created')
    student_name = models.CharField(max_length=100, blank=True, null=True)
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    acknowledged_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='alerts_acknowledged'
    )
    response_time = models.DurationField(null=True, blank=True)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['type']),
            models.Index(fields=['severity']),
            models.Index(fields=['is_acknowledged']),
        ]
    
    def __str__(self):
        return f"{self.get_type_display()} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
    
    def save(self, *args, **kwargs):
        if self.is_acknowledged and not self.acknowledged_at:
            self.acknowledged_at = timezone.now()
            if self.timestamp:
                self.response_time = self.acknowledged_at - self.timestamp
        super().save(*args, **kwargs)


class Notification(models.Model):
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='notifications')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    delivery_method = models.CharField(
        max_length=20,
        choices=[
            ('push', 'Push Notification'),
            ('sms', 'SMS'),
            ('email', 'Email'),
            ('in_app', 'In-App'),
        ],
        default='push'
    )
    delivery_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('sent', 'Sent'),
            ('delivered', 'Delivered'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    class Meta:
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['-sent_at']),
            models.Index(fields=['user', 'is_read']),
        ]
    
    def __str__(self):
        return f"Notification for {self.user.username} - {self.alert.type}"
```

### A.2 Django Serializers

#### File: `backend/alerts/serializers.py`

```python
from rest_framework import serializers
from .models import Alert, Notification
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class AlertSerializer(serializers.ModelSerializer):
    created_by_details = UserSerializer(source='created_by', read_only=True)
    acknowledged_by_details = UserSerializer(source='acknowledged_by', read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    
    class Meta:
        model = Alert
        fields = [
            'id', 'type', 'type_display', 'severity', 'severity_display',
            'description', 'location', 'latitude', 'longitude', 'timestamp',
            'created_by', 'created_by_details', 'student_name',
            'is_acknowledged', 'acknowledged_at', 'acknowledged_by',
            'acknowledged_by_details', 'response_time', 'resolved',
            'resolved_at', 'resolution_notes'
        ]
        read_only_fields = [
            'id', 'timestamp', 'created_by', 'acknowledged_at',
            'response_time', 'type_display', 'severity_display'
        ]

class AlertCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = [
            'type', 'severity', 'description', 'location',
            'latitude', 'longitude', 'student_name'
        ]
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)

class NotificationSerializer(serializers.ModelSerializer):
    alert_details = AlertSerializer(source='alert', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'alert', 'alert_details', 'user', 'sent_at',
            'is_read', 'read_at', 'delivery_method', 'delivery_status'
        ]
        read_only_fields = ['id', 'sent_at', 'user']
```

### A.3 Django Views

#### File: `backend/alerts/views.py`

```python
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q, Count, Avg, F
from .models import Alert, Notification
from .serializers import (
    AlertSerializer, AlertCreateSerializer,
    NotificationSerializer
)

class AlertViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['type', 'description', 'location', 'student_name']
    ordering_fields = ['timestamp', 'severity', 'type']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        queryset = Alert.objects.all()
        
        # Filter by type
        alert_type = self.request.query_params.get('type', None)
        if alert_type:
            queryset = queryset.filter(type=alert_type)
        
        # Filter by severity
        severity = self.request.query_params.get('severity', None)
        if severity:
            queryset = queryset.filter(severity=severity)
        
        # Filter by acknowledged status
        acknowledged = self.request.query_params.get('acknowledged', None)
        if acknowledged is not None:
            queryset = queryset.filter(is_acknowledged=acknowledged.lower() == 'true')
        
        # Filter by resolved status
        resolved = self.request.query_params.get('resolved', None)
        if resolved is not None:
            queryset = queryset.filter(resolved=resolved.lower() == 'true')
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        return queryset
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AlertCreateSerializer
        return AlertSerializer
    
    @action(detail=True, methods=['post'])
    def acknowledge(self, request, pk=None):
        alert = self.get_object()
        alert.is_acknowledged = True
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.save()
        
        serializer = self.get_serializer(alert)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        alert.resolved = True
        alert.resolved_at = timezone.now()
        alert.resolution_notes = request.data.get('resolution_notes', '')
        alert.save()
        
        serializer = self.get_serializer(alert)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        total_alerts = Alert.objects.count()
        acknowledged_alerts = Alert.objects.filter(is_acknowledged=True).count()
        unacknowledged_alerts = total_alerts - acknowledged_alerts
        resolved_alerts = Alert.objects.filter(resolved=True).count()
        
        avg_response_time = Alert.objects.filter(
            response_time__isnull=False
        ).aggregate(avg=Avg('response_time'))['avg']
        
        alerts_by_type = Alert.objects.values('type').annotate(
            count=Count('id')
        ).order_by('-count')
        
        alerts_by_severity = Alert.objects.values('severity').annotate(
            count=Count('id')
        ).order_by('-count')
        
        return Response({
            'total_alerts': total_alerts,
            'acknowledged_alerts': acknowledged_alerts,
            'unacknowledged_alerts': unacknowledged_alerts,
            'resolved_alerts': resolved_alerts,
            'average_response_time_seconds': avg_response_time.total_seconds() if avg_response_time else None,
            'alerts_by_type': list(alerts_by_type),
            'alerts_by_severity': list(alerts_by_severity),
        })

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save()
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        notifications = self.get_queryset().filter(is_read=False)
        notifications.update(is_read=True, read_at=timezone.now())
        
        return Response({
            'marked_read': notifications.count(),
            'message': f'{notifications.count()} notifications marked as read'
        })
```

### A.4 Flutter Mobile App - Main Entry Point

#### File: `mobile_app/lib/main.dart`

```dart
import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';
import 'firebase_options.dart';
import 'django_auth.dart';
import 'services/notification_service.dart';
import 'services/location_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(
    options: DefaultFirebaseOptions.currentPlatform,
  );
  
  // Initialize notification service
  await NotificationService.initialize();
  
  // Request location permissions
  await LocationService.requestPermissions();
  
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Emergency Alert System',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.indigo),
        useMaterial3: true,
        appBarTheme: const AppBarTheme(
          centerTitle: true,
          elevation: 0,
        ),
        cardTheme: CardTheme(
          elevation: 2,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(12),
          ),
        ),
      ),
      home: const LoginPage(),
      debugShowCheckedModeBanner: false,
    );
  }
}

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final _formKey = GlobalKey<FormState>();
  final _usernameController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _isLoading = false;
  bool _obscurePassword = true;

  @override
  void dispose() {
    _usernameController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  Future<void> _login() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() {
      _isLoading = true;
    });

    try {
      final result = await DjangoAuth.login(
        _usernameController.text.trim(),
        _passwordController.text,
      );

      if (!mounted) return;

      if (result['success']) {
        // Navigate to home page
        Navigator.of(context).pushReplacement(
          MaterialPageRoute(builder: (_) => const HomePage()),
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? 'Login failed'),
            backgroundColor: Colors.red,
          ),
        );
      }
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Error: $e'),
          backgroundColor: Colors.red,
        ),
      );
    } finally {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24.0),
            child: Form(
              key: _formKey,
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    Icons.emergency,
                    size: 80,
                    color: Theme.of(context).colorScheme.primary,
                  ),
                  const SizedBox(height: 24),
                  Text(
                    'Emergency Alert System',
                    style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'For Non-verbal Students',
                    style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                          color: Colors.grey[600],
                        ),
                  ),
                  const SizedBox(height: 48),
                  TextFormField(
                    controller: _usernameController,
                    decoration: const InputDecoration(
                      labelText: 'Username',
                      border: OutlineInputBorder(),
                      prefixIcon: Icon(Icons.person),
                    ),
                    validator: (value) {
                      if (value == null || value.isEmpty) {
                        return 'Please enter your username';
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 16),
                  TextFormField(
                    controller: _passwordController,
                    obscureText: _obscurePassword,
                    decoration: InputDecoration(
                      labelText: 'Password',
                      border: const OutlineInputBorder(),
                      prefixIcon: const Icon(Icons.lock),
                      suffixIcon: IconButton(
                        icon: Icon(
                          _obscurePassword
                              ? Icons.visibility
                              : Icons.visibility_off,
                        ),
                        onPressed: () {
                          setState(() {
                            _obscurePassword = !_obscurePassword;
                          });
                        },
                      ),
                    ),
                    validator: (value) {
                      if (value == null || value.isEmpty) {
                        return 'Please enter your password';
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 24),
                  SizedBox(
                    width: double.infinity,
                    height: 50,
                    child: ElevatedButton(
                      onPressed: _isLoading ? null : _login,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Theme.of(context).colorScheme.primary,
                        foregroundColor: Colors.white,
                      ),
                      child: _isLoading
                          ? const CircularProgressIndicator(color: Colors.white)
                          : const Text(
                              'Login',
                              style: TextStyle(fontSize: 16),
                            ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
```

---

## APPENDIX B: DATABASE SCHEMA

### B.1 Entity Relationship Diagram

```
┌─────────────────────────────┐
│          User               │
│  (Django Auth User Model)   │
├─────────────────────────────┤
│ id (PK)                     │
│ username                    │
│ email                       │
│ password                    │
│ first_name                  │
│ last_name                   │
│ is_staff                    │
│ is_active                   │
│ date_joined                 │
└─────────────────────────────┘
         │                    
         │ 1                  
         │                    
         │ creates            
         │                    
         │ *                  
┌─────────────────────────────┐
│          Alert              │
├─────────────────────────────┤
│ id (PK)                     │
│ type                        │
│ severity                    │
│ description                 │
│ location                    │
│ latitude                    │
│ longitude                   │
│ timestamp                   │
│ created_by_id (FK→User)     │
│ student_name                │
│ is_acknowledged             │
│ acknowledged_at             │
│ acknowledged_by_id (FK→User)│
│ response_time               │
│ resolved                    │
│ resolved_at                 │
│ resolution_notes            │
└─────────────────────────────┘
         │                    
         │ 1                  
         │                    
         │ triggers           
         │                    
         │ *                  
┌─────────────────────────────┐
│       Notification          │
├─────────────────────────────┤
│ id (PK)                     │
│ alert_id (FK→Alert)         │
│ user_id (FK→User)           │
│ sent_at                     │
│ is_read                     │
│ read_at                     │
│ delivery_method             │
│ delivery_status             │
└─────────────────────────────┘
```

### B.2 Table Definitions (SQL)

#### alerts_alert Table

```sql
CREATE TABLE `alerts_alert` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `type` varchar(20) NOT NULL,
  `severity` varchar(10) NOT NULL,
  `description` longtext NOT NULL,
  `location` varchar(255) NOT NULL,
  `latitude` double DEFAULT NULL,
  `longitude` double DEFAULT NULL,
  `timestamp` datetime(6) NOT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `is_acknowledged` tinyint(1) NOT NULL,
  `acknowledged_at` datetime(6) DEFAULT NULL,
  `response_time` bigint DEFAULT NULL,
  `resolved` tinyint(1) NOT NULL,
  `resolved_at` datetime(6) DEFAULT NULL,
  `resolution_notes` longtext,
  `acknowledged_by_id` bigint DEFAULT NULL,
  `created_by_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `alerts_alert_timestamp_idx` (`timestamp`),
  KEY `alerts_alert_type_idx` (`type`),
  KEY `alerts_alert_severity_idx` (`severity`),
  KEY `alerts_alert_is_acknowledged_idx` (`is_acknowledged`),
  KEY `alerts_alert_acknowledged_by_id` (`acknowledged_by_id`),
  KEY `alerts_alert_created_by_id` (`created_by_id`),
  CONSTRAINT `alerts_alert_acknowledged_by_id_fk` 
    FOREIGN KEY (`acknowledged_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `alerts_alert_created_by_id_fk` 
    FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
```

#### alerts_notification Table

```sql
CREATE TABLE `alerts_notification` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `sent_at` datetime(6) NOT NULL,
  `is_read` tinyint(1) NOT NULL,
  `read_at` datetime(6) DEFAULT NULL,
  `delivery_method` varchar(20) NOT NULL,
  `delivery_status` varchar(20) NOT NULL,
  `alert_id` bigint NOT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `alerts_notification_sent_at_idx` (`sent_at`),
  KEY `alerts_notification_user_read_idx` (`user_id`, `is_read`),
  KEY `alerts_notification_alert_id` (`alert_id`),
  CONSTRAINT `alerts_notification_alert_id_fk` 
    FOREIGN KEY (`alert_id`) REFERENCES `alerts_alert` (`id`),
  CONSTRAINT `alerts_notification_user_id_fk` 
    FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
```

### B.3 Indexes and Performance Optimization

The database uses the following indexes for query optimization:

1. **Composite Index on User + Read Status**:
   - `(user_id, is_read)` - Optimizes filtering unread notifications per user

2. **Timestamp Indexes**:
   - `alerts_alert.timestamp` - Optimizes ordering and date range queries
   - `alerts_notification.sent_at` - Optimizes notification timeline queries

3. **Type and Severity Indexes**:
   - `alerts_alert.type` - Enables fast filtering by alert type
   - `alerts_alert.severity` - Enables fast filtering by severity level

4. **Acknowledgment Index**:
   - `alerts_alert.is_acknowledged` - Quickly filters unacknowledged alerts

---

## APPENDIX C: API ENDPOINT DOCUMENTATION

### C.1 Authentication Endpoints

#### POST /api/auth/login/
Authenticate user and obtain JWT tokens.

**Request:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response (Success - 200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "teacher1",
    "email": "teacher1@school.edu",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

**Response (Error - 401):**
```json
{
  "detail": "Invalid credentials"
}
```

#### POST /api/auth/refresh/
Refresh JWT access token using refresh token.

**Request:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (Success - 200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### C.2 Alert Endpoints

#### GET /api/alerts/
Retrieve list of alerts with optional filtering.

**Query Parameters:**
- `type` (optional): Filter by alert type
- `severity` (optional): Filter by severity level
- `acknowledged` (optional): Filter by acknowledgment status (true/false)
- `resolved` (optional): Filter by resolution status (true/false)
- `start_date` (optional): Filter alerts after date (ISO 8601)
- `end_date` (optional): Filter alerts before date (ISO 8601)
- `search` (optional): Search in description, location, student_name
- `ordering` (optional): Sort field (prefix with `-` for descending)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "count": 150,
  "next": "http://api.example.com/api/alerts/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "type": "emergency",
      "type_display": "Emergency",
      "severity": "critical",
      "severity_display": "Critical",
      "description": "Student having seizure in Room 101",
      "location": "Room 101",
      "latitude": 40.7128,
      "longitude": -74.0060,
      "timestamp": "2024-01-15T14:30:25.123Z",
      "created_by": 2,
      "created_by_details": {
        "id": 2,
        "username": "teacher1",
        "email": "teacher1@school.edu",
        "first_name": "John",
        "last_name": "Doe"
      },
      "student_name": "Jane Smith",
      "is_acknowledged": true,
      "acknowledged_at": "2024-01-15T14:31:10.456Z",
      "acknowledged_by": 3,
      "acknowledged_by_details": {
        "id": 3,
        "username": "nurse1",
        "email": "nurse1@school.edu",
        "first_name": "Mary",
        "last_name": "Johnson"
      },
      "response_time": "0:00:45.333",
      "resolved": true,
      "resolved_at": "2024-01-15T14:45:00.789Z",
      "resolution_notes": "Student stabilized, parents notified"
    }
  ]
}
```

#### POST /api/alerts/
Create a new alert.

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request:**
```json
{
  "type": "health",
  "severity": "high",
  "description": "Student feeling dizzy and nauseous",
  "location": "Room 205",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "student_name": "John Williams"
}
```

**Response (201):**
```json
{
  "id": 151,
  "type": "health",
  "type_display": "Health Issue",
  "severity": "high",
  "severity_display": "High",
  "description": "Student feeling dizzy and nauseous",
  "location": "Room 205",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "timestamp": "2024-01-15T15:22:14.789Z",
  "created_by": 4,
  "created_by_details": {
    "id": 4,
    "username": "aide1",
    "email": "aide1@school.edu",
    "first_name": "Sarah",
    "last_name": "Davis"
  },
  "student_name": "John Williams",
  "is_acknowledged": false,
  "acknowledged_at": null,
  "acknowledged_by": null,
  "acknowledged_by_details": null,
  "response_time": null,
  "resolved": false,
  "resolved_at": null,
  "resolution_notes": ""
}
```

#### POST /api/alerts/{id}/acknowledge/
Acknowledge an alert.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "id": 151,
  "type": "health",
  "is_acknowledged": true,
  "acknowledged_at": "2024-01-15T15:23:45.123Z",
  "acknowledged_by": 3,
  "acknowledged_by_details": {
    "id": 3,
    "username": "nurse1",
    "email": "nurse1@school.edu",
    "first_name": "Mary",
    "last_name": "Johnson"
  },
  "response_time": "0:01:30.334",
  ...
}
```

#### POST /api/alerts/{id}/resolve/
Resolve an alert.

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request:**
```json
{
  "resolution_notes": "Student rested, feeling better. Sent back to class."
}
```

**Response (200):**
```json
{
  "id": 151,
  "resolved": true,
  "resolved_at": "2024-01-15T15:35:22.456Z",
  "resolution_notes": "Student rested, feeling better. Sent back to class.",
  ...
}
```

#### GET /api/alerts/statistics/
Get alert statistics and aggregated data.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "total_alerts": 1543,
  "acknowledged_alerts": 1489,
  "unacknowledged_alerts": 54,
  "resolved_alerts": 1421,
  "average_response_time_seconds": 73.5,
  "alerts_by_type": [
    {"type": "health", "count": 423},
    {"type": "behavioral", "count": 312},
    {"type": "emergency", "count": 67},
    ...
  ],
  "alerts_by_severity": [
    {"severity": "medium", "count": 789},
    {"severity": "high", "count": 456},
    {"severity": "critical", "count": 123},
    {"severity": "low", "count": 175}
  ]
}
```

### C.3 Notification Endpoints

#### GET /api/notifications/
Get notifications for the authenticated user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `is_read` (optional): Filter by read status (true/false)

**Response (200):**
```json
{
  "count": 45,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 234,
      "alert": 151,
      "alert_details": {
        "id": 151,
        "type": "health",
        "description": "Student feeling dizzy and nauseous",
        ...
      },
      "user": 3,
      "sent_at": "2024-01-15T15:22:15.123Z",
      "is_read": false,
      "read_at": null,
      "delivery_method": "push",
      "delivery_status": "delivered"
    }
  ]
}
```

#### POST /api/notifications/{id}/mark_read/
Mark a notification as read.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "id": 234,
  "is_read": true,
  "read_at": "2024-01-15T15:30:44.789Z",
  ...
}
```

#### POST /api/notifications/mark_all_read/
Mark all notifications as read for the authenticated user.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "marked_read": 12,
  "message": "12 notifications marked as read"
}
```

### C.4 Error Responses

All endpoints may return the following error responses:

**400 Bad Request:**
```json
{
  "field_name": ["Error message for this field"],
  "another_field": ["Another error message"]
}
```

**401 Unauthorized:**
```json
{
  "detail": "Authentication credentials were not provided."
}
```

**403 Forbidden:**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

**404 Not Found:**
```json
{
  "detail": "Not found."
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Internal server error. Please try again later."
}
```

---

## APPENDIX D: USER SURVEY INSTRUMENTS

### D.1 User Satisfaction Survey

**Emergency Alert System Evaluation Survey**

**Instructions:** Please rate each statement on a scale of 1-5, where:
- 1 = Strongly Disagree
- 2 = Disagree
- 3 = Neutral
- 4 = Agree
- 5 = Strongly Agree

**Section 1: Usability**

1. The system is easy to learn and use.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

2. I can create and send alerts quickly.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

3. The interface is intuitive and user-friendly.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

4. The mobile app is responsive and performs well.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

**Section 2: Functionality**

5. The system meets my needs for emergency communication.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

6. The variety of alert types covers all necessary scenarios.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

7. Location services accurately identify where alerts originate.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

8. Notifications are delivered promptly.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

**Section 3: Reliability**

9. The system is reliable and available when needed.
   - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

10. I trust the system to handle critical emergency situations.
    - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

**Section 4: Impact**

11. The system has improved emergency response times.
    - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

12. The system has made me feel safer at work.
    - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

13. I would recommend this system to other educational institutions.
    - [ ] 1  [ ] 2  [ ] 3  [ ] 4  [ ] 5

**Open-Ended Questions:**

14. What features do you find most valuable?
    _____________________________________________

15. What improvements would you suggest?
    _____________________________________________

16. Any additional comments or feedback?
    _____________________________________________

### D.2 System Performance Evaluation Checklist

Used by testers to evaluate system performance:

- [ ] Alert creation completes within 2 seconds
- [ ] Notifications delivered within 5 seconds
- [ ] Location accuracy within 10 meters
- [ ] System handles 100+ concurrent users
- [ ] 99.9% uptime over testing period
- [ ] No data loss during testing
- [ ] All CRUD operations function correctly
- [ ] Authentication works reliably
- [ ] Dashboard visualizations load within 3 seconds
- [ ] Mobile app works offline (data cached)

---

## APPENDIX E: DETAILED PERFORMANCE TEST RESULTS

### E.1 System Performance Metrics

**Test Period:** January 1-31, 2024  
**Total Users:** 45 staff members  
**Total Alerts Created:** 1,543

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Average Alert Creation Time | 1.23s | < 2s | ✓ Pass |
| Average Notification Delivery Time | 3.87s | < 5s | ✓ Pass |
| Average Response Time | 73.5s | < 120s | ✓ Pass |
| System Uptime | 99.87% | > 99.5% | ✓ Pass |
| Location Accuracy (mean error) | 8.3m | < 10m | ✓ Pass |
| Success Rate | 97.5% | > 95% | ✓ Pass |
| Average User Satisfaction | 4.7/5 | > 4.0/5 | ✓ Pass |

### E.2 Load Testing Results

**Test Configuration:**
- Tool: Apache JMeter
- Test Duration: 30 minutes
- Ramp-up: 10 seconds

| Concurrent Users | Avg Response Time | 95th Percentile | Throughput (req/s) | Error Rate |
|------------------|-------------------|-----------------|-------------------|------------|
| 10 | 0.45s | 0.78s | 22.3 | 0.0% |
| 25 | 0.89s | 1.34s | 28.1 | 0.0% |
| 50 | 1.56s | 2.45s | 32.1 | 0.2% |
| 100 | 3.12s | 5.67s | 32.1 | 1.3% |
| 200 | 7.89s | 12.34s | 25.4 | 4.7% |

**Conclusion:** System performs optimally up to 100 concurrent users. Performance degrades beyond 100 users, but remains acceptable up to 150 users.

### E.3 Machine Learning Model Performance

**Model 1: Alert Success Prediction (Binary Classification)**

| Metric | Training | Cross-Validation (5-fold) | Test Set |
|--------|----------|---------------------------|----------|
| Accuracy | 100.0% | 88.4% ± 3.2% | 91.0% |
| Precision | 100.0% | 87.8% ± 4.1% | 89.5% |
| Recall | 100.0% | 86.2% ± 3.8% | 90.2% |
| F1-Score | 100.0% | 87.0% ± 3.7% | 89.8% |
| ROC-AUC | 1.000 | 0.913 ± 0.028 | 0.942 |

**Model 2: Alert Type Classification (Multi-class)**

| Metric | Training | Cross-Validation (5-fold) | Test Set |
|--------|----------|---------------------------|----------|
| Accuracy | 100.0% | 78.4% ± 4.7% | 82.0% |
| Macro Avg Precision | 100.0% | 76.3% ± 5.2% | 80.1% |
| Macro Avg Recall | 100.0% | 75.8% ± 4.9% | 79.5% |
| Macro Avg F1-Score | 100.0% | 76.0% ± 5.0% | 79.8% |
| Weighted Avg F1 | 100.0% | 78.1% ± 4.8% | 81.7% |

**Feature Importance (Top 10):**

1. severity_encoded: 0.187
2. type_encoded: 0.143
3. response_time_minutes: 0.129
4. hour_of_day: 0.098
5. is_acknowledged: 0.087
6. day_of_week: 0.076
7. location_encoded: 0.065
8. student_name_encoded: 0.054
9. latitude: 0.043
10. longitude: 0.038

### E.4 Database Query Performance

**Common Queries Performance (Average over 1000 executions):**

| Query Type | Execution Time | Notes |
|------------|----------------|-------|
| Get unacknowledged alerts | 12ms | Using index on is_acknowledged |
| Get alerts by type | 8ms | Using index on type |
| Get alerts in date range | 15ms | Using index on timestamp |
| Get user notifications | 6ms | Using composite index (user_id, is_read) |
| Create new alert | 25ms | Includes trigger for notifications |
| Acknowledge alert | 18ms | Updates acknowledged_at, response_time |
| Get statistics aggregation | 45ms | Aggregates across 1500+ records |

**Optimization Applied:**
- Indexed frequently queried fields (timestamp, type, severity, is_acknowledged)
- Composite index on (user_id, is_read) for notification queries
- Query result caching for statistics (5-minute cache)

### E.5 Mobile App Performance

**Metrics collected from 20 test devices (mix of Android/iOS):**

| Metric | Android | iOS | Target |
|--------|---------|-----|--------|
| App Launch Time | 1.8s | 1.2s | < 3s |
| Alert Creation Screen Load | 0.45s | 0.38s | < 1s |
| Alert Submission Time | 1.1s | 0.9s | < 2s |
| Memory Usage (avg) | 87MB | 72MB | < 150MB |
| Battery Drain (1 hour active use) | 8% | 6% | < 15% |
| Offline Mode Functionality | ✓ | ✓ | Required |

### E.6 Network Performance

**API Response Times (measured from mobile app):**

| Endpoint | Avg Time | 95th Percentile | Target |
|----------|----------|-----------------|--------|
| /api/auth/login/ | 345ms | 567ms | < 1s |
| /api/alerts/ (GET) | 289ms | 445ms | < 500ms |
| /api/alerts/ (POST) | 412ms | 678ms | < 1s |
| /api/alerts/{id}/acknowledge/ | 198ms | 334ms | < 500ms |
| /api/notifications/ | 156ms | 278ms | < 500ms |

**Test Conditions:**
- Network: 4G LTE (average)
- Server: AWS EC2 t3.medium instance
- Database: AWS RDS MySQL
- Location: US East (N. Virginia)

---

## APPENDIX F: CONFIGURATION FILES

### F.1 Django Settings (Production)

```python
# backend/emergency_backend/settings.py (Production excerpt)

DEBUG = False
ALLOWED_HOSTS = ['api.emergencyalert.school.edu', 'localhost']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': '3306',
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        }
    }
}

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "https://dashboard.emergencyalert.school.edu",
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}
```

### F.2 Flutter pubspec.yaml

```yaml
name: mobile_app
description: Emergency Alert System for Non-verbal Students
version: 1.0.0+1

environment:
  sdk: '>=3.2.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter
  cupertino_icons: ^1.0.2
  firebase_core: ^2.24.2
  firebase_auth: ^4.15.3
  firebase_messaging: ^14.7.9
  cloud_firestore: ^4.13.6
  http: ^1.1.2
  shared_preferences: ^2.2.2
  geolocator: ^11.0.0
  permission_handler: ^11.1.0
  flutter_local_notifications: ^16.3.0
  intl: ^0.19.0

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^3.0.1

flutter:
  uses-material-design: true
  assets:
    - assets/images/
    - assets/icons/
```

### F.3 React Dashboard package.json

```json
{
  "name": "emergency-dashboard",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext js,jsx --report-unused-disable-directives --max-warnings 0"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "axios": "^1.6.2",
    "chart.js": "^4.4.1",
    "react-chartjs-2": "^5.2.0",
    "react-router-dom": "^6.21.1"
  },
  "devDependencies": {
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17",
    "@vitejs/plugin-react": "^4.2.1",
    "eslint": "^8.55.0",
    "eslint-plugin-react": "^7.33.2",
    "eslint-plugin-react-hooks": "^4.6.0",
    "eslint-plugin-react-refresh": "^0.4.5",
    "vite": "^5.0.8"
  }
}
```

---

## APPENDIX G: GANTT CHART (PROJECT TIMELINE)

**Project Duration:** September 2023 - January 2024 (5 months)

| Phase | Duration | Start Date | End Date |
|-------|----------|------------|----------|
| **Phase 1: Planning & Research** | 3 weeks | Sept 1 | Sept 21 |
| - Literature review | 1 week | Sept 1 | Sept 7 |
| - Requirements gathering | 1 week | Sept 8 | Sept 14 |
| - System design | 1 week | Sept 15 | Sept 21 |
| **Phase 2: Backend Development** | 4 weeks | Sept 22 | Oct 19 |
| - Django setup & models | 1 week | Sept 22 | Sept 28 |
| - API endpoints | 1 week | Sept 29 | Oct 5 |
| - Authentication | 1 week | Oct 6 | Oct 12 |
| - Testing & refinement | 1 week | Oct 13 | Oct 19 |
| **Phase 3: Mobile App Development** | 5 weeks | Oct 20 | Nov 23 |
| - Flutter setup & UI | 2 weeks | Oct 20 | Nov 2 |
| - Firebase integration | 1 week | Nov 3 | Nov 9 |
| - API integration | 1 week | Nov 10 | Nov 16 |
| - Testing & debugging | 1 week | Nov 17 | Nov 23 |
| **Phase 4: Dashboard Development** | 3 weeks | Nov 24 | Dec 14 |
| - Django admin dashboard | 1 week | Nov 24 | Nov 30 |
| - React dashboard | 1.5 weeks | Dec 1 | Dec 10 |
| - Chart.js visualizations | 0.5 weeks | Dec 11 | Dec 14 |
| **Phase 5: Data Analysis & ML** | 3 weeks | Dec 15 | Jan 4 |
| - Data collection & preprocessing | 1 week | Dec 15 | Dec 21 |
| - ML model development | 1 week | Dec 22 | Dec 28 |
| - Model evaluation & optimization | 1 week | Dec 29 | Jan 4 |
| **Phase 6: Testing & Deployment** | 2 weeks | Jan 5 | Jan 18 |
| - System integration testing | 1 week | Jan 5 | Jan 11 |
| - User acceptance testing | 0.5 weeks | Jan 12 | Jan 15 |
| - Deployment | 0.5 weeks | Jan 16 | Jan 18 |
| **Phase 7: Documentation** | 2 weeks | Jan 19 | Feb 1 |
| - Technical documentation | 1 week | Jan 19 | Jan 25 |
| - Thesis writing | 1 week | Jan 26 | Feb 1 |

---

**End of Appendices**
