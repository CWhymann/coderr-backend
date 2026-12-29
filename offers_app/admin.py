"""Admin registration for offers."""

from django.contrib import admin

from offers_app.models import Offer, OfferDetail


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    """Admin configuration for the Offer model."""

    list_display = ('id', 'title', 'user', 'created_at', 'updated_at')
    search_fields = ('title', 'description', 'user__username')


@admin.register(OfferDetail)
class OfferDetailAdmin(admin.ModelAdmin):
    """Admin configuration for the OfferDetail model."""

    list_display = ('id', 'offer', 'title', 'offer_type',
                    'price', 'delivery_time_in_days')
    list_filter = ('offer_type',)
    search_fields = ('title',)
