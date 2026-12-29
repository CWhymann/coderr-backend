"""Serializers for user registration and login."""

from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.authtoken.models import Token

from profiles_app.models import Profile


class RegistrationSerializer(serializers.Serializer):
    """Validate registration data and create user, profile and token."""

    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    repeated_password = serializers.CharField(write_only=True)
    type = serializers.ChoiceField(choices=['customer', 'business'])

    def validate(self, attrs):
        """Ensure password and repeated password match."""
        if attrs['password'] != attrs['repeated_password']:
            raise serializers.ValidationError('Passwords do not match.')
        return attrs

    def create(self, validated_data):
        """Create the user, related profile and auth token."""
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )
        Profile.objects.create(user=user, type=validated_data['type'])
        Token.objects.create(user=user)
        return user


class LoginSerializer(serializers.Serializer):
    """Validate login credentials."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
