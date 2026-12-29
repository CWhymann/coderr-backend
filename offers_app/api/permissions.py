"""Permissions for offer access."""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsBusinessUser(BasePermission):
    """Allow access only to business users."""

    def has_permission(self, request, view):
        """Check that the user has a business profile."""
        profile = getattr(request.user, 'profile', None)
        return bool(profile and profile.type == 'business')


class IsOfferOwner(BasePermission):
    """Allow write access only to the owner of the offer."""

    def has_object_permission(self, request, view, obj):
        """Allow safe methods and restrict writes to the owner."""
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user
