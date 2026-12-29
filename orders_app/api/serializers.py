from rest_framework import serializers
from offers_app.models import OfferDetail
from orders_app.models import Order


def _order_fields(offer_detail):
    return {
        'title': offer_detail.title,
        'revisions': offer_detail.revisions,
        'delivery_time_in_days': offer_detail.delivery_time_in_days,
        'price': offer_detail.price,
        'features': offer_detail.features,
        'offer_type': offer_detail.offer_type,
    }


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            'id',
            'customer_user',
            'business_user',
            'title',
            'revisions',
            'delivery_time_in_days',
            'price',
            'features',
            'offer_type',
            'status',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'customer_user',
                            'business_user', 'created_at', 'updated_at']


class OrderCreateSerializer(serializers.ModelSerializer):
    offer_detail_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Order
        fields = ['offer_detail_id']

    def validate_offer_detail_id(self, value):
        if not OfferDetail.objects.filter(id=value).exists():
            raise serializers.ValidationError('Offer detail not found.')
        return value

    def create(self, validated_data):
        offer_detail = OfferDetail.objects.get(
            id=validated_data['offer_detail_id'])
        return Order.objects.create(
            customer_user=self.context['request'].user,
            business_user=offer_detail.offer.user,
            status='in_progress',
            **_order_fields(offer_detail),
        )


class OrderUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status']