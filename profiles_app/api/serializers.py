"""Serializers for user profiles."""

from rest_framework import serializers

from profiles_app.models import Profile


class ProfileSerializer(serializers.ModelSerializer):
    """Serialize profile data including the related user email."""

    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email')
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        """Metadata for the profile serializer."""

        model = Profile
        fields = [
            'user',
            'username',
            'first_name',
            'last_name',
            'file',
            'location',
            'tel',
            'description',
            'working_hours',
            'type',
            'email',
            'created_at',
        ]
        read_only_fields = ['user', 'username', 'type', 'created_at']

    def to_representation(self, instance):
        """Return empty strings instead of null for text fields."""
        data = super().to_representation(instance)
        text_fields = ['first_name', 'last_name', 'location',
                       'tel', 'description', 'working_hours']
        for field in text_fields:
            if data.get(field) is None:
                data[field] = ''
        return data

    def update(self, instance, validated_data):
        """Update the profile and the related user email if given."""
        user_data = validated_data.pop('user', {})
        if 'email' in user_data:
            instance.user.email = user_data['email']
            instance.user.save()
        return super().update(instance, validated_data)
