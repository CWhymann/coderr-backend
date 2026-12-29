"""Models for offers and their detail packages."""

from django.contrib.auth.models import User
from django.db import models


class Offer(models.Model):
    """An offer created by a business user."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='offers')
    title = models.CharField(max_length=255)
    image = models.ImageField(
        upload_to='offer_images/', blank=True, null=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the offer title."""
        return self.title

    class Meta:
        """Metadata for the Offer model."""

        verbose_name = 'Offer'
        verbose_name_plural = 'Offers'
        ordering = ['-updated_at']


class OfferDetail(models.Model):
    """One package detail (basic, standard, premium) of an offer."""

    OFFER_TYPE_CHOICES = [
        ('basic', 'Basic'),
        ('standard', 'Standard'),
        ('premium', 'Premium'),
    ]

    offer = models.ForeignKey(
        Offer, on_delete=models.CASCADE, related_name='details')
    title = models.CharField(max_length=255)
    revisions = models.IntegerField()
    delivery_time_in_days = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    features = models.JSONField(default=list)
    offer_type = models.CharField(
        max_length=20, choices=OFFER_TYPE_CHOICES)

    def __str__(self):
        """Return detail title and offer type."""
        return f'{self.title} ({self.offer_type})'

    class Meta:
        """Metadata for the OfferDetail model."""

        verbose_name = 'OfferDetail'
        verbose_name_plural = 'OfferDetails'
        ordering = ['id']
