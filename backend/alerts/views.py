from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordResetForm
from django.core.mail import send_mail
from django.conf import settings

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny, BasePermission
from rest_framework import status
from django.shortcuts import get_object_or_404


class IsTeacherOrAdmin(BasePermission):
    """
    Custom permission to only allow teachers, admins, or superusers to access dashboard data.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superusers always have access
        if request.user.is_superuser or request.user.is_staff:
            return True
            
        # Check if user has a profile and is teacher/admin
        if hasattr(request.user, 'profile'):
            return request.user.profile.is_teacher_or_admin
            
        return False
# --- Wear OS endpoints ---
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wear_alert_history(request):
	# Return recent alerts for the authenticated user
	alerts = Alert.objects.filter(user=request.user).order_by('-timestamp')[:20]
	serializer = AlertSerializer(alerts, many=True)
	return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def wear_acknowledge_alert(request):
	alert_id = request.data.get('alert_id')
	if not alert_id:
		return Response({'error': 'alert_id required'}, status=400)
	alert = get_object_or_404(Alert, id=alert_id, user=request.user)
	alert.acknowledged = True
	alert.save()
	return Response({'success': True})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wear_list_devices(request):
	devices = Device.objects.filter(user=request.user)
	return Response([
		{'id': d.id, 'fcm_token': d.fcm_token, 'created_at': d.created_at} for d in devices
	])

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def wear_delete_device(request, device_id):
	device = get_object_or_404(Device, id=device_id, user=request.user)
	device.delete()
	return Response({'success': True})
from rest_framework.response import Response
from rest_framework import status, viewsets
from .models import Notification, Alert, Device
from .serializers import NotificationSerializer, AlertSerializer
from pyfcm import FCMNotification

# Suggestion imports
from .suggestion_models import Suggestion
from .suggestion_serializers import SuggestionSerializer
from rest_framework.decorators import action
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_alert_suggestion(request, alert_id):
	alert = get_object_or_404(Alert, id=alert_id)
	suggestion_text = request.data.get('suggestion')
	if not suggestion_text:
		return Response({'error': 'Suggestion required.'}, status=400)
	suggestion, created = Suggestion.objects.update_or_create(
		alert=alert, user=request.user,
		defaults={'suggestion': suggestion_text}
	)
	serializer = SuggestionSerializer(suggestion)
	return Response(serializer.data, status=201 if created else 200)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_user_suggestions(request):
	suggestions = Suggestion.objects.filter(user=request.user)
	serializer = SuggestionSerializer(suggestions, many=True)
	return Response(serializer.data)

# --- Notification ViewSet ---
class NotificationViewSet(viewsets.ModelViewSet):
	queryset = Notification.objects.all().order_by('-created_at')
	serializer_class = NotificationSerializer
	permission_classes = [IsAuthenticated]

	def get_queryset(self):
		user = self.request.user
		# For dashboard users (teachers/admins), show all notifications
		if (getattr(user, 'is_superuser', False) or 
		    getattr(user, 'is_staff', False) or 
		    (hasattr(user, 'profile') and user.profile.is_teacher_or_admin)):
			return Notification.objects.all().order_by('-created_at')
		
		# For students, show only their own notifications
		return Notification.objects.filter(user=user).order_by('-created_at')

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)

# --- Alert ViewSet with notification trigger ---
class AlertViewSet(viewsets.ModelViewSet):
	queryset = Alert.objects.all().order_by('-timestamp')
	serializer_class = AlertSerializer
	
	def get_permissions(self):
		"""
		Instantiates and returns the list of permissions that this view requires.
		"""
		if self.action in ['list', 'retrieve']:
			# For viewing alerts, require teacher/admin permissions
			permission_classes = [IsTeacherOrAdmin]
		else:
			# For creating alerts, only authenticated users (students)
			permission_classes = [IsAuthenticated]
		return [permission() for permission in permission_classes]

	def get_queryset(self):
		user = self.request.user
		print(f"[DEBUG] AlertViewSet.get_queryset called by user: {user} (is_superuser={getattr(user, 'is_superuser', False)})")
		
		# For dashboard users (teachers/admins/superusers), show all alerts
		if (getattr(user, 'is_superuser', False) or 
		    getattr(user, 'is_staff', False) or 
		    (hasattr(user, 'profile') and user.profile.is_teacher_or_admin)):
			return Alert.objects.all().order_by('-timestamp')
		
		# For students, show only their own alerts
		return Alert.objects.filter(user=user).order_by('-timestamp')

	def perform_create(self, serializer):
		alert = serializer.save(user=self.request.user)
		# Create a notification for the alert
		Notification.objects.create(
			user=self.request.user,
			alert=alert,
			message=f"{alert.type} alert created.",
			type='alert',
		)
		# TODO: Fix FCM push notifications later
		# Send FCM push - temporarily disabled due to API changes
		# devices = Device.objects.filter(user=self.request.user)
		# push_service = FCMNotification(api_key="YOUR_FCM_SERVER_KEY")
		# for device in devices:
		# 	push_service.notify_single_device(
		# 		registration_id=device.fcm_token,
		# 		message_title="Emergency Alert",
		# 		message_body=f"{alert.type} alert created.",
		# 		data_message={"alert_id": alert.id}
		# 	)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
	"""
	Get current user's profile information including permissions
	"""
	user = request.user
	profile_data = {
		'id': user.id,
		'username': user.username,
		'email': user.email,
		'first_name': user.first_name,
		'last_name': user.last_name,
		'is_superuser': user.is_superuser,
		'is_staff': user.is_staff,
		'user_type': 'student',  # default
		'can_access_dashboard': user.is_superuser or user.is_staff,
	}
	
	# Add profile information if exists
	if hasattr(user, 'profile'):
		profile_data.update({
			'user_type': user.profile.user_type,
			'phone_number': user.profile.phone_number,
			'emergency_contact': user.profile.emergency_contact,
			'can_access_dashboard': user.profile.is_teacher_or_admin,
		})
	
	return Response(profile_data)

@api_view(['GET'])
@permission_classes([IsTeacherOrAdmin])
def list_users(request):
	User = get_user_model()
	users = User.objects.all().values('id', 'username', 'email')
	return Response(list(users))

@api_view(['POST']) 
@permission_classes([AllowAny])
def register(request):
	User = get_user_model()
	username = request.data.get('username')
	email = request.data.get('email')
	password = request.data.get('password')
	if not username or not email or not password:
		return Response({'error': 'All fields required.'}, status=status.HTTP_400_BAD_REQUEST)
	if User.objects.filter(username=username).exists():
		return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)
	if User.objects.filter(email=email).exists():
		return Response({'error': 'Email already exists.'}, status=status.HTTP_400_BAD_REQUEST)
	user = User.objects.create_user(username=username, email=email, password=password)
	return Response({'success': True, 'user_id': user.id})

@api_view(['POST']) 
@permission_classes([AllowAny])
def create_user_from_firebase(request):
	"""
	Create Django user automatically when Firebase user signs up
	"""
	from django.contrib.auth.models import Group
	
	User = get_user_model()
	username = request.data.get('username')
	email = request.data.get('email')
	password = request.data.get('password')
	
	if not username or not email or not password:
		return Response({'error': 'All fields required.'}, status=status.HTTP_400_BAD_REQUEST)
	
	# Check if user already exists
	if User.objects.filter(username=username).exists():
		return Response({'message': 'User already exists.'}, status=status.HTTP_200_OK)
	
	# Create the user
	user = User.objects.create_user(username=username, email=email, password=password)
	
	# Assign to appropriate group based on email domain
	if 'student' in username.lower():
		group, created = Group.objects.get_or_create(name='Student')
		user.groups.add(group)
		user.first_name = 'Student'
	elif 'teacher' in username.lower():
		group, created = Group.objects.get_or_create(name='Teacher')
		user.groups.add(group)
		user.first_name = 'Teacher'
	elif 'caregiver' in username.lower():
		group, created = Group.objects.get_or_create(name='Caregiver')
		user.groups.add(group)
		user.first_name = 'Caregiver'
	
	user.save()
	
	return Response({
		'success': True, 
		'user_id': user.id,
		'message': f'Django user {username} created successfully.'
	})

@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset(request):
	email = request.data.get('email')
	if not email:
		return Response({'error': 'Email required.'}, status=status.HTTP_400_BAD_REQUEST)
	User = get_user_model()
	if not User.objects.filter(email=email).exists():
		return Response({'error': 'No user with that email.'}, status=status.HTTP_400_BAD_REQUEST)
	# Send a simple email for demonstration (replace with Django's password reset in production)
	send_mail(
		'Password Reset Requested',
		'A password reset was requested for your account. Please contact admin to reset your password.',
		settings.DEFAULT_FROM_EMAIL,
		[email],
		fail_silently=True,
	)
	return Response({'success': True})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_device(request):
    fcm_token = request.data.get('fcm_token')
    if not fcm_token:
        return Response({'error': 'FCM token required.'}, status=400)
    Device.objects.update_or_create(
        user=request.user,
        fcm_token=fcm_token
    )
    return Response({'success': True})
