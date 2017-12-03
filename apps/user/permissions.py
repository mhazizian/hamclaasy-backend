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
