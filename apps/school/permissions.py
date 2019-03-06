from rest_framework import permissions


class ManagerPermission(permissions.BasePermission):
    """
    Global permission check for Manager.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_manager
