"""Serializers for business reviews."""

from rest_framework import serializers

from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Serialize and validate reviews."""

    reviewer = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        """Metadata for the review serializer."""

        model = Review
        fields = [
            'id',
            'business_user',
            'reviewer',
            'rating',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'reviewer', 'created_at', 'updated_at']

    def validate(self, attrs):
        """Reject a second review by the same reviewer."""
        request = self.context.get('request')
        business_user = attrs.get('business_user')
        if request and business_user:
            exists = Review.objects.filter(
                reviewer=request.user,
                business_user=business_user
            ).exists()
            if exists:
                raise serializers.ValidationError(
                    'You have already reviewed this business user.'
                )
        return attrs


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Serialize the editable review fields rating and description."""

    class Meta:
        """Metadata for the review update serializer."""

        model = Review
        fields = ['rating', 'description']
