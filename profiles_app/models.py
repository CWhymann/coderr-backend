"""Models for user profiles."""

from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    """Profile data for a customer or business user."""

    TYPE_CHOICES = [
        ('customer', 'Customer'),
        ('business', 'Business'),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile')
    type = models.CharField(
        max_length=20, choices=TYPE_CHOICES, default='customer')
    first_name = models.CharField(max_length=100, blank=True, default='')
    last_name = models.CharField(max_length=100, blank=True, default='')
    file = models.ImageField(
        upload_to='profile_pictures/', blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, default='')
    tel = models.CharField(max_length=50, blank=True, default='')
    description = models.TextField(blank=True, default='')
    working_hours = models.CharField(max_length=100, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return username and profile type."""
        return f'{self.user.username} ({self.type})'

    class Meta:
        """Metadata for the Profile model."""

        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'
        ordering = ['id']
