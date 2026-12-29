"""Models for business reviews."""

from django.contrib.auth.models import User
from django.db import models


class Review(models.Model):
    """A review written by a customer for a business user."""

    business_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='reviews_received')
    reviewer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='reviews_given')
    rating = models.IntegerField()
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return reviewer and business username."""
        return (f'Review by {self.reviewer.username} '
                f'for {self.business_user.username}')

    class Meta:
        """Metadata for the Review model."""

        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ['-updated_at']
        unique_together = ('reviewer', 'business_user')
