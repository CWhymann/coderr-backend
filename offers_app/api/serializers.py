"""Serializers for offers and their detail packages."""

from django.urls import reverse
from rest_framework import serializers

from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    """Serialize a single offer detail package."""

    class Meta:
        """Metadata for the offer detail serializer."""

        model = OfferDetail
        fields = [
            'id', 'title', 'revisions', 'delivery_time_in_days',
            'price', 'features', 'offer_type',
        ]


class OfferDetailUrlSerializer(serializers.ModelSerializer):
    """Serialize an offer detail as id and absolute URL."""

    url = serializers.SerializerMethodField()

    class Meta:
        """Metadata for the offer detail URL serializer."""

        model = OfferDetail
        fields = ['id', 'url']

    def get_url(self, obj):
        """Return the absolute URL of the offer detail."""
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(
                reverse('offerdetail-detail', args=[obj.id]))
        return reverse('offerdetail-detail', args=[obj.id])


class OfferListSerializer(serializers.ModelSerializer):
    """Serialize an offer for list and retrieve responses."""

    details = OfferDetailUrlSerializer(many=True, read_only=True)
    min_price = serializers.SerializerMethodField()
    min_delivery_time = serializers.SerializerMethodField()
    user_details = serializers.SerializerMethodField()

    class Meta:
        """Metadata for the offer list serializer."""

        model = Offer
        fields = [
            'id', 'user', 'title', 'image', 'description',
            'created_at', 'updated_at', 'details', 'min_price',
            'min_delivery_time', 'user_details',
        ]

    def get_min_price(self, obj):
        """Return the lowest price of all offer details."""
        return min((d.price for d in obj.details.all()), default=0)

    def get_min_delivery_time(self, obj):
        """Return the shortest delivery time of all offer details."""
        delivery_times = (
            d.delivery_time_in_days for d in obj.details.all())
        return min(delivery_times, default=0)

    def get_user_details(self, obj):
        """Return selected profile data of the offer creator."""
        profile = getattr(obj.user, 'profile', None)
        return {
            'first_name': getattr(profile, 'first_name', ''),
            'last_name': getattr(profile, 'last_name', ''),
            'username': obj.user.username
        }


class OfferDetailReadSerializer(OfferListSerializer):
    """Serialize an offer without the creator's user details."""

    class Meta(OfferListSerializer.Meta):
        """Metadata for the offer detail read serializer."""

        fields = [
            'id', 'user', 'title', 'image', 'description',
            'created_at', 'updated_at', 'details', 'min_price',
            'min_delivery_time',
        ]


class OfferWriteSerializer(serializers.ModelSerializer):
    """Validate and write offers including their detail packages."""

    details = OfferDetailSerializer(many=True)

    class Meta:
        """Metadata for the offer write serializer."""

        model = Offer
        fields = ['id', 'title', 'image', 'description', 'details']
        read_only_fields = ['id']

    def validate_details(self, value):
        """Require three details with unique offer types on create."""
        types = [d.get('offer_type') for d in value]
        if len(types) != len(set(types)):
            raise serializers.ValidationError(
                'offer_type values must be unique.')
        if self.instance is None and len(value) != 3:
            raise serializers.ValidationError(
                'An offer must have exactly 3 details.')
        return value

    def create(self, validated_data):
        """Create an offer with all nested detail packages."""
        details_data = validated_data.pop('details')
        validated_data['user'] = self.context['request'].user
        offer = Offer.objects.create(**validated_data)
        for detail_data in details_data:
            OfferDetail.objects.create(offer=offer, **detail_data)
        return offer

    def update(self, instance, validated_data):
        """Update an offer and optionally its nested details."""
        details_data = validated_data.pop('details', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if details_data:
            self._update_details(instance, details_data)
        return instance

    def _update_details(self, instance, details_data):
        """Update existing offer details identified by offer_type."""
        for d_data in details_data:
            detail = instance.details.filter(
                offer_type=d_data.get('offer_type')).first()
            if not detail:
                raise serializers.ValidationError(
                    'Unknown offer_type in details.')
            for attr, value in d_data.items():
                setattr(detail, attr, value)
            detail.save()
