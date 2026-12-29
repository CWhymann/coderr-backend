"""Permissions for review access."""

from rest_framework.permissions import BasePermission


class IsCustomer(BasePermission):
    """Allow access only to customer users."""

    def has_permission(self, request, view):
        """Check that the user has a customer profile."""
        profile = getattr(request.user, 'profile', None)
        return bool(profile and profile.type == 'customer')


class IsReviewOwner(BasePermission):
    """Allow write access only to the review's author."""

    def has_object_permission(self, request, view, obj):
        """Check that the request user wrote the review."""
        return obj.reviewer == request.user
