from django.shortcuts import render
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Avg
from django.utils import timezone
from datetime import timedelta
from alerts.models import Alert, Notification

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

def index(request):
    """Landing page with KPIs"""
    db_ok = False
    db_error = None
    pending_migrations = None

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_ok = True

        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        pending_migrations = len(plan)
    except Exception as e:
        db_error = str(e)

    # Calculate KPIs
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    
    total_alerts = Alert.objects.count()
    alerts_today = Alert.objects.filter(timestamp__date=today).count()
    alerts_this_week = Alert.objects.filter(timestamp__date__gte=week_ago).count()
    unacknowledged_alerts = Alert.objects.filter(acknowledged=False).count()
    
    # Alert type breakdown
    alert_types = Alert.objects.values('type').annotate(count=Count('type')).order_by('-count')[:5]
    
    # Recent alerts
    recent_alerts = Alert.objects.all().select_related('user').order_by('-timestamp')[:10]
    for alert in recent_alerts:
        alert.suggested_action = get_suggested_action(alert.type)

    # User stats
    total_users = User.objects.count()
    active_users = Alert.objects.filter(timestamp__date__gte=week_ago).values('user').distinct().count()

    apis = [
        {"name": "Alerts API", "url": "/api/alerts/", "desc": "Create/list alerts (Token auth)"},
        {"name": "Notifications API", "url": "/api/notifications/", "desc": "User notifications"},
        {"name": "User Profile API", "url": "/api/user-profile/", "desc": "Get current user info"},
        {"name": "Create Django User", "url": "/api/create-user-from-firebase/", "desc": "Create user with Firebase data"},
        {"name": "DRF Token Auth", "url": "/api-token-auth/", "desc": "Obtain auth token"},
        {"name": "Django Admin", "url": "/admin/", "desc": "Admin UI"},
    ]

    context = {
        "db_ok": db_ok,
        "db_error": db_error,
        "pending_migrations": pending_migrations,
        "apis": apis,
        "total_alerts": total_alerts,
        "alerts_today": alerts_today,
        "alerts_this_week": alerts_this_week,
        "unacknowledged_alerts": unacknowledged_alerts,
        "alert_types": alert_types,
        "recent_alerts": recent_alerts,
        "total_users": total_users,
        "active_users": active_users,
    }

    return render(request, "dashboard/index.html", context)

def alerts_view(request):
    """All alerts page"""
    alerts = Alert.objects.all().select_related('user').order_by('-timestamp')
    for alert in alerts:
        alert.suggested_action = get_suggested_action(alert.type)
    return render(request, "dashboard/alerts.html", {"alerts": alerts})

def users_view(request):
    """Users management page"""
    users = User.objects.all().prefetch_related('alert_set')
    for user in users:
        user.alert_count = user.alert_set.count()
        user.recent_alert = user.alert_set.order_by('-timestamp').first()
    return render(request, "dashboard/users.html", {"users": users})

def notifications_view(request):
    """Notifications page"""
    notifications = Notification.objects.all().select_related('user', 'alert').order_by('-created_at')
    return render(request, "dashboard/notifications.html", {"notifications": notifications})

def analytics_view(request):
    """Analytics and visualizations page"""
    import json
    from datetime import datetime
    
    # Alert type statistics
    alert_types = list(Alert.objects.values('type').annotate(count=Count('type')).order_by('-count'))
    alert_type_labels = [item['type'] for item in alert_types]
    alert_type_counts = [item['count'] for item in alert_types]
    
    # Calculate total for percentages
    total_for_percent = sum(alert_type_counts) if alert_type_counts else 0
    for item in alert_types:
        item['percentage'] = round((item['count'] / total_for_percent * 100), 1) if total_for_percent > 0 else 0
    
    # Alerts by day (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    alerts_by_day = list(
        Alert.objects.filter(timestamp__gte=thirty_days_ago)
        .extra(select={'day': 'DATE(timestamp)'})
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )
    alert_day_labels = [item['day'].strftime('%m/%d') for item in alerts_by_day]
    alert_day_counts = [item['count'] for item in alerts_by_day]
    
    # Alerts by hour (today)
    today = timezone.now().date()
    alerts_by_hour = list(
        Alert.objects.filter(timestamp__date=today)
        .extra(select={'hour': 'HOUR(timestamp)'})
        .values('hour')
        .annotate(count=Count('id'))
        .order_by('hour')
    )
    alert_hour_labels = [f"{item['hour']}:00" for item in alerts_by_hour]
    alert_hour_counts = [item['count'] for item in alerts_by_hour]
    
    # Acknowledged vs Unacknowledged
    acknowledged_count = Alert.objects.filter(acknowledged=True).count()
    unacknowledged_count = Alert.objects.filter(acknowledged=False).count()
    
    # Top users
    user_alerts = list(User.objects.annotate(alert_count=Count('alert')).order_by('-alert_count')[:10])
    user_labels = [u.username for u in user_alerts]
    user_counts = [u.alert_count for u in user_alerts]
    
    # Alert response time stats
    total_alerts = Alert.objects.count()
    alerts_today = Alert.objects.filter(timestamp__date=today).count()
    alerts_this_week = Alert.objects.filter(timestamp__date__gte=today - timedelta(days=7)).count()
    
    # Notification stats
    notifications_count = Notification.objects.count()
    read_notifications = Notification.objects.filter(read=True).count()
    unread_notifications = notifications_count - read_notifications
    
    context = {
        "alert_types": alert_types,
        "alerts_by_day": alerts_by_day,
        "user_alerts": user_alerts,
        # Chart.js data as JSON
        "alert_type_labels": json.dumps(alert_type_labels),
        "alert_type_counts": json.dumps(alert_type_counts),
        "alert_day_labels": json.dumps(alert_day_labels),
        "alert_day_counts": json.dumps(alert_day_counts),
        "alert_hour_labels": json.dumps(alert_hour_labels),
        "alert_hour_counts": json.dumps(alert_hour_counts),
        "acknowledged_count": acknowledged_count,
        "unacknowledged_count": unacknowledged_count,
        "user_labels": json.dumps(user_labels),
        "user_counts": json.dumps(user_counts),
        "total_alerts": total_alerts,
        "alerts_today": alerts_today,
        "alerts_this_week": alerts_this_week,
        "notifications_count": notifications_count,
        "read_notifications": read_notifications,
        "unread_notifications": unread_notifications,
    }
    return render(request, "dashboard/analytics.html", context)

def reports_view(request):
    """Reports page"""
    return render(request, "dashboard/reports.html")
