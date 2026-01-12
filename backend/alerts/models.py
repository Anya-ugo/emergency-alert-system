from django.contrib.auth import get_user_model
from django.db import models


class UserProfile(models.Model):
    USER_TYPES = [
        ('student', 'Student'),
        ('teacher', 'Teacher/Caregiver'),
        ('admin', 'Admin'),
    ]
    
    user = models.OneToOneField(get_user_model(), on_delete=models.CASCADE, related_name='profile')
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='student')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    emergency_contact = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_user_type_display()}"

    @property
    def is_teacher_or_admin(self):
        return self.user_type in ['teacher', 'admin'] or self.user.is_staff or self.user.is_superuser

class Alert(models.Model):
    ALERT_TYPES = [
        ('SOS', 'SOS'),
        ('Pain', 'Pain'),
        ('Bathroom', 'Bathroom'),
        ('Thirsty', 'Thirsty'),
        ('Hungry', 'Hungry'),
        ('Tired', 'Tired'),
        ('Scared', 'Scared'),
        ('Sick', 'Sick'),
        ('Help', 'Help'),
        ('Question', 'Question'),
        ('Break', 'Break'),
        ('Uncomfortable', 'Uncomfortable'),
    ]
    
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    type = models.CharField(max_length=20, choices=ALERT_TYPES)
    message = models.TextField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user.username} - {self.type} at {self.timestamp}"

class Notification(models.Model):
	user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='notifications')
	alert = models.ForeignKey(Alert, on_delete=models.CASCADE, null=True, blank=True)
	message = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)
	read = models.BooleanField(default=False)
	type = models.CharField(max_length=32, default='alert')

	def __str__(self):
		return f"Notification for {self.user} ({'read' if self.read else 'unread'})"

class Device(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    fcm_token = models.CharField(max_length=256)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} device"
