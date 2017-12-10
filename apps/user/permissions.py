from rest_framework import permissions


class TeacherPermission(permissions.BasePermission):
    """
    Global permission check for Teacher.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_teacher


class ParentPermission(permissions.BasePermission):
    """
    Global permission check for Parent.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_parent


class StudentPermission(permissions.BasePermission):
    """
    Global permission check for Student.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_student

class ClassPermission(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to edit it.
    Assumes the model instance has an `owner` attribute.
    """

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user
