"""API views for user profiles."""

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from profiles_app.models import Profile

from .permissions import IsOwner
from .serializers import ProfileSerializer


class ProfileDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve or update a single user profile."""

    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    lookup_field = 'user_id'
    lookup_url_kwarg = 'pk'
    http_method_names = ['get', 'patch']


class BusinessProfileListView(generics.ListAPIView):
    """List all business profiles."""

    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only business profiles."""
        return Profile.objects.filter(type='business')


class CustomerProfileListView(generics.ListAPIView):
    """List all customer profiles."""

    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only customer profiles."""
        return Profile.objects.filter(type='customer')
