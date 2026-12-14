from django.urls import reverse
from rest_framework import serializers
from offers_app.models import Offer, OfferDetail


class OfferDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = OfferDetail
        fields = ['id', 'title', 'revisions', 'delivery_time_in_days', 'price', 'features', 'offer_type']


class OfferDetailUrlSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ['id', 'url']

    def get_url(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(reverse('offerdetail-detail', args=[obj.id]))
        return reverse('offerdetail-detail', args=[obj.id])


class OfferListSerializer(serializers.ModelSerializer):
    details = OfferDetailUrlSerializer(many=True, read_only=True)
    min_price = serializers.SerializerMethodField()
    min_delivery_time = serializers.SerializerMethodField()
    user_details = serializers.SerializerMethodField()

    class Meta:
        model = Offer
        fields = ['id', 'user', 'title', 'image', 'description', 'created_at', 'updated_at', 'details', 'min_price', 'min_delivery_time', 'user_details']

    def get_min_price(self, obj):
        return min((d.price for d in obj.details.all()), default=0)

    def get_min_delivery_time(self, obj):
        return min((d.delivery_time_in_days for d in obj.details.all()), default=0)

    def get_user_details(self, obj):
        profile = getattr(obj.user, 'profile', None)
        return {
            'first_name': getattr(profile, 'first_name', ''),
            'last_name': getattr(profile, 'last_name', ''),
            'username': obj.user.username
        }


class OfferDetailReadSerializer(OfferListSerializer):
    class Meta(OfferListSerializer.Meta):
        fields = ['id', 'user', 'title', 'image', 'description', 'created_at', 'updated_at', 'details', 'min_price', 'min_delivery_time']


class OfferWriteSerializer(serializers.ModelSerializer):
    details = OfferDetailSerializer(many=True)

    class Meta:
        model = Offer
        fields = ['id', 'title', 'image', 'description', 'details']
        read_only_fields = ['id']

    def validate_details(self, value):
        if self.instance is None and len(value) != 3:
            raise serializers.ValidationError('An offer must have exactly 3 details.')
        return value

    def create(self, validated_data):
        details_data = validated_data.pop('details')
        validated_data['user'] = self.context['request'].user
        offer = Offer.objects.create(**validated_data)
        for detail_data in details_data:
            OfferDetail.objects.create(offer=offer, **detail_data)
        return offer

    def update(self, instance, validated_data):
        details_data = validated_data.pop('details', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if details_data:
            self._update_details(instance, details_data)
        return instance

    def _update_details(self, instance, details_data):
        for d_data in details_data:
            d_id = d_data.pop('id', None)
            d_type = d_data.get('offer_type')
            detail = instance.details.filter(id=d_id).first() if d_id else instance.details.filter(offer_type=d_type).first()
            if detail:
                for attr, value in d_data.items():
                    setattr(detail, attr, value)
                detail.save()