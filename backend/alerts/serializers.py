from rest_framework import serializers
from .models import Alert, Notification, Device

def get_suggested_action(alert_type):
    """Return suggested action based on alert type"""
    suggestions = {
        'SOS': '🚨 Call emergency services immediately. Check student location.',
        'Pain': '💊 Send medical staff. Check if medication needed.',
        'Bathroom': '🚻 Send assistance immediately.',
        'Thirsty': '💧 Provide water or beverage.',
        'Hungry': '🍎 Provide snack or meal.',
        'Tired': '😴 Allow rest period. Check if unwell.',
        'Upset': '🤗 Send counselor. Provide emotional support.',
        'Scared': '🛡️ Send trusted caregiver. Ensure safety.',
        'Overwhelmed': '🧘 Move to quiet space. Reduce stimuli.',
        'Sick': '🏥 Contact nurse. Check temperature.',
        'Help': '👋 Send available staff member.',
        'Attention': '👀 Teacher should check on student.',
        'Question': '❓ Teacher should address query.',
        'Break': '☕ Allow short break. Ensure supervision.',
        'Play': '⚽ Provide movement break or recess.',
        'Friend': '👥 Facilitate peer interaction. Monitor conflict.',
        'TooLoud': '🔇 Reduce noise. Move to quieter area.',
        'TooHot': '🌡️ Adjust temperature. Provide cooling.',
        'TooCold': '🥶 Adjust temperature. Provide warming.',
        'Uncomfortable': '👕 Check clothing, seating, position.',
        'Medicine': '💊 Administer scheduled medication.',
        'Injury': '🩹 Send first aid. Assess severity.',
    }
    return suggestions.get(alert_type, '📋 Assess situation and respond appropriately.')

class AlertSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    suggested_action = serializers.SerializerMethodField()
    
    class Meta:
        model = Alert
        fields = ['id', 'user', 'username', 'type', 'message', 'latitude', 
                  'longitude', 'timestamp', 'acknowledged', 'suggested_action']
        read_only_fields = ['user', 'timestamp']
    
    def get_suggested_action(self, obj):
        return get_suggested_action(obj.type)

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'user', 'alert', 'message', 'created_at', 'read', 'type']
        read_only_fields = ['user', 'created_at']
