"""Permissions for order access."""

from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    """Allow access only to customer users."""

    def has_permission(self, request, view):
        """Check that the user has a customer profile."""
        profile = getattr(request.user, 'profile', None)
        return bool(profile and profile.type == 'customer')


class IsBusinessUser(BasePermission):
    """Allow access only to business users."""

    def has_permission(self, request, view):
        """Check that the user has a business profile."""
        profile = getattr(request.user, 'profile', None)
        return bool(profile and profile.type == 'business')


class IsOrderBusinessUser(BasePermission):
    """Allow object access only to the order's business user."""

    def has_object_permission(self, request, view, obj):
        """Check that the request user is the order's business user."""
        return obj.business_user == request.user
