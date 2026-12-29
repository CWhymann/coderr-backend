from rest_framework.permissions import BasePermission


class IsCustomerUser(BasePermission):
    def has_permission(self, request, view):
        profile = getattr(request.user, 'profile', None)
        return bool(profile and profile.type == 'customer')


class IsBusinessUser(BasePermission):
    def has_permission(self, request, view):
        profile = getattr(request.user, 'profile', None)
        return bool(profile and profile.type == 'business')


class IsOrderBusinessUser(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.business_user == request.user
