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


class ClassOwnerPermission(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to edit it.
    Assumes the model instance has an `owner` attribute.
    """

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class ClassStudentPermission(permissions.BasePermission):
    """
    Object-level permission for Class to only allow student of an object
    """

    def has_object_permission(self, request, view, obj):
        return request.user.joined_classes.filter(pk=obj.id).exists()


class ClassParentPermission(permissions.BasePermission):
    """
    Object-level permission for Class to only allow student of an object
    """

    def has_object_permission(self, request, view, obj):
        for student in request.user.childes.all():
            if obj.students.filter(pk=student.id).exists():
                return True
        return False


class TeacherStudentPermission(permissions.BasePermission):
    """
    Object-level permission for (Class,Student) to only allow Class owner or student itself
    """

    def has_object_permission(self, request, view, obj):
        if obj.klass.owner == request.user:
            return True

        if obj.student == request.user:
            return True

        return False
