from rest_framework.permissions import BasePermission


class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        profile = getattr(request.user, 'profile', None)
        return bool(profile and profile.type == 'customer')


class IsReviewOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.reviewer == request.user
