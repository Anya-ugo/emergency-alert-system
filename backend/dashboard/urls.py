from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('alerts/', views.alerts_view, name='alerts'),
    path('users/', views.users_view, name='users'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('reports/', views.reports_view, name='reports'),
]