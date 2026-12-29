"""Permissions for profile access."""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwner(BasePermission):
    """Allow write access only to the owner of the profile."""

    def has_object_permission(self, request, view, obj):
        """Allow safe methods and restrict writes to the owner."""
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user
