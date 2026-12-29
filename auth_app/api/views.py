"""API views for user registration and login."""

from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegistrationSerializer, LoginSerializer


def _user_payload(user, token):
    """Return the shared token and user data payload."""
    return {
        'token': token.key,
        'username': user.username,
        'email': user.email,
        'user_id': user.id,
    }


def _authenticate(credentials):
    """Authenticate a user from validated login credentials."""
    return authenticate(
        username=credentials['username'],
        password=credentials['password'])


class RegistrationView(APIView):
    """Register a new customer or business user."""

    permission_classes = [AllowAny]

    def post(self, request):
        """Create a user and return the auth token and user data."""
        serializer = RegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response(
                _user_payload(user, token),
                status=status.HTTP_201_CREATED)
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Authenticate an existing user and return a token."""

    permission_classes = [AllowAny]

    def post(self, request):
        """Validate credentials and return the auth token and user data."""
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = _authenticate(serializer.validated_data)
            if user:
                token, _ = Token.objects.get_or_create(user=user)
                return Response(
                    _user_payload(user, token),
                    status=status.HTTP_200_OK)
        return Response(
            {'detail': 'Invalid credentials'},
            status=status.HTTP_400_BAD_REQUEST)
