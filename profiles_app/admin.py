"""Admin registration for profiles."""

from django.contrib import admin

from profiles_app.models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Admin configuration for the Profile model."""

    list_display = ('id', 'user', 'type', 'first_name',
                    'last_name', 'location')
    list_filter = ('type',)
    search_fields = ('user__username', 'first_name', 'last_name')
