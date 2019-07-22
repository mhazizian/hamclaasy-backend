from rest_framework import permissions
from apps.school.models import JoinRequestSchool

class ManagerPermission(permissions.BasePermission):
    """
    Global permission check for Manager.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_manager


class ManagerJoinRequestObjectPermission(permissions.BasePermission):
    """
    Object-level permission by Manager for JoinRequest
    """

    @classmethod
    def has_perm(cls, user, join_request):
        return join_request.school.manager == user

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, join_request=obj)


class TeacherJoinRequestObjectPermission(permissions.BasePermission):
    """
    Object-level permission by Teacher for JoinRequest
    """

    @classmethod
    def has_perm(cls, user, join_request):
        return join_request.klass.owner == user

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, join_request=obj)


class ManagerClassPermission(permissions.BasePermission):
    """
    Class & Manger-related Permission
    """

    @classmethod
    def has_perm(cls, manager, klass):
        return klass.school.manager.id == manager.id

    def has_object_permission(self, request, view, obj):
        return self.has_perm(manager=request.user, klass=obj)


class ManagerSchoolPermission(permissions.BasePermission):
    """
    School & Manger-related Permission
    """

    @classmethod
    def has_perm(cls, manager, school):
        return school.manager.id == manager.id

    def has_object_permission(self, request, view, obj):
        return self.has_perm(manager=request.user, school=obj)


class ManagerKlassPermission(permissions.BasePermission):
    """
    Checking manager has permission to access the klass
    """

    def has_perm(self, manager, klass):
        qs = JoinRequestSchool.objects.filter(school__manager=manager, klass=klass)
        return qs.exists()

    def has_object_permission(self, request, view, obj):
        return self.has_perm(manager=request.user, klass=obj)
