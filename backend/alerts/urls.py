from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (AlertViewSet, NotificationViewSet, register, password_reset, 
                   list_users, register_device, wear_alert_history, wear_acknowledge_alert, 
                   wear_list_devices, wear_delete_device, save_alert_suggestion, 
                   list_user_suggestions, user_profile, create_user_from_firebase)
from rest_framework.authtoken.views import obtain_auth_token

router = DefaultRouter()
router.register(r'alerts', AlertViewSet)
router.register(r'notifications', NotificationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('profile/', user_profile, name='user_profile'),
    path('register/', register, name='register'),
    path('create-user-from-firebase/', create_user_from_firebase, name='create_user_from_firebase'),
    path('password-reset/', password_reset, name='password_reset'),
    path('users/', list_users, name='list_users'),
    path('wear/register-device/', register_device, name='register_device'),
    path('wear/alerts/', wear_alert_history, name='wear_alert_history'),
    path('wear/acknowledge/', wear_acknowledge_alert, name='wear_acknowledge_alert'),
    path('wear/devices/', wear_list_devices, name='wear_list_devices'),
    path('wear/devices/<int:device_id>/', wear_delete_device, name='wear_delete_device'),
    path('alerts/<int:alert_id>/suggestion/', save_alert_suggestion, name='save_alert_suggestion'),
    path('suggestions/', list_user_suggestions, name='list_user_suggestions'),
]
