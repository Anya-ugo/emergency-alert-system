from django.db import models
from django.conf import settings
from .models import Alert

class Suggestion(models.Model):
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='suggestions')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    suggestion = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Suggestion for alert {self.alert_id} by {self.user.username}"