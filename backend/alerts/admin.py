from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Alert, Notification, Device, UserProfile
from .suggestion_models import Suggestion


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_user_type', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'profile__user_type')
    
    def get_user_type(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.get_user_type_display()
        return 'No Profile'
    get_user_type.short_description = 'User Type'


class AlertAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type', 'timestamp', 'acknowledged', 'latitude', 'longitude')
    list_filter = ('type', 'acknowledged', 'timestamp')
    search_fields = ('user__username', 'user__email', 'type')
    readonly_fields = ('timestamp',)


class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type', 'phone_number', 'emergency_contact', 'created_at')
    list_filter = ('user_type', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone_number')


# Unregister the default User admin and register our custom one
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

admin.site.register(UserProfile, UserProfileAdmin)
admin.site.register(Alert, AlertAdmin)
admin.site.register(Notification)
admin.site.register(Device)
admin.site.register(Suggestion)

# Customize admin site headers
admin.site.site_header = 'Emergency Alert System Admin'
admin.site.site_title = 'Emergency Alert Admin'
admin.site.index_title = 'Welcome to Emergency Alert Administration'
