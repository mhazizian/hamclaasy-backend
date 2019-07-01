from rest_framework import permissions
from rest_framework.generics import get_object_or_404

from apps.conversation.models import ConversationMembers
from apps.klass.models import ClassCoTeacherMembership, Class
from apps.note.models import Note
from apps.school.permissions import ManagerClassPermission
from apps.user.models import User
from utils import exc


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


class TeacherOrParentOrManagerPermission(permissions.BasePermission):
    """
    Global permission check for Student.
    """

    def has_permission(self, request, view):
        return (
                request.user and
                request.user.is_authenticated and
                (
                        request.user.is_parent or
                        request.user.is_teacher or
                        request.user.is_manager
                )
        )


class ClassOwnerPermission(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to edit it.
    Assumes the model instance has an `owner` attribute.
    """

    @classmethod
    def has_perm(cls, user, klass):
        return klass.owner == user

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class ClassDetailPermission(permissions.BasePermission):
    @classmethod
    def has_perm(cls, user, klass, request):
        return (ClassOwnerPermission.has_perm(user, klass) or
                (request.method in permissions.SAFE_METHODS and ClassCoTeacherPermission.has_perm(user, klass))
                )

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj, request)


class ClassStudentPermission(permissions.BasePermission):
    """
    Object-level permission for Class to only allow student of an object
    """

    @classmethod
    def has_perm(cls, user, klass):
        return user.joined_classes.filter(id=klass.id).exists()

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class ClassParentPermission(permissions.BasePermission):
    """
    Object-level permission for Class to only allow student of an object
    """

    @classmethod
    def has_perm(cls, user, klass):
        for student in user.childes.all():
            if klass.students.filter(pk=student.id).exists():
                return True
        return False

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


def has_class_permission(user, klass):
    """
    permission for class memberships
    """
    return (
            ClassOwnerPermission.has_perm(user, klass)
            or ClassStudentPermission.has_perm(user, klass)
            or ClassParentPermission.has_perm(user, klass)
            or ClassCoTeacherPermission.has_perm(user, klass)
    )


class ClassPermission(permissions.BasePermission):
    """
    Object-level permission for Class to only allow members
    (teacher, student, parent) of class to view it
    """

    @classmethod
    def has_perm(cls, user, klass):
        return (
                ClassOwnerPermission.has_perm(user, klass)
                or ClassStudentPermission.has_perm(user, klass)
                or ClassParentPermission.has_perm(user, klass)
                or ClassCoTeacherPermission.has_perm(user, klass)
        )

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class TeacherStudentPermission(permissions.BasePermission):
    """
    Object-level permission for (Class,Student) to only allow Class owner
    or student itself
    """

    def has_object_permission(self, request, view, obj):
        if obj.klass.owner == request.user:
            return True

        if obj.student == request.user:
            return True

        return False


class TeacherPostPermission(permissions.BasePermission):
    """
    Object-level permission for Post to only allow Class owner
    """

    @classmethod
    def has_perm(cls, user, post):
        return ClassOwnerPermission.has_perm(user, post.klass)

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class ParentPostPermission(permissions.BasePermission):
    """
    Object-level permission for Post to only allow Class parents
    """

    @classmethod
    def has_perm(cls, user, post):
        return ClassParentPermission.has_perm(user, post.klass)

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class ManagerPostPermission(permissions.BasePermission):
    """
    Object-level permission for Post to only allow School manager
    """

    @classmethod
    def has_perm(cls, user, post):
        return ManagerClassPermission.has_perm(user, post.klass)

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class StudentPostPermission(permissions.BasePermission):
    """
    Object-level permission for Post to only allow Class students
    """

    @classmethod
    def has_perm(cls, user, post):
        return ClassStudentPermission.has_perm(user, post.klass)

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class SeePostPermission(permissions.BasePermission):
    """
    Object-level permission for Post to only allow class teachers and
    it's parents
    """

    @classmethod
    def has_perm(cls, post, user):
        return TeacherPostPermission.has_perm(user, post) \
               or ParentPostPermission.has_perm(user, post) \
               or ManagerPostPermission.has_permission(user, post)

    def has_object_permission(self, request, view, obj):
        return self.has_perm(obj, request.user)


class GroupAdminPermission(permissions.BasePermission):
    """
    Object-level permission for Group for it's creator(admin)
    """

    def has_object_permission(self, request, view, obj):
        return obj.creator == request.user


class GroupPermission(permissions.BasePermission):
    """
    Object-level permission to view group
    """

    def has_object_permission(self, request, view, obj):
        return (
                obj.members.filter(id=request.user.id).exists()
                or request.user == obj.klass.owner
                or request.user in User.objects.filter(classes_as_co_teacher=obj.klass)
        )


class ConversationPermission(permissions.BasePermission):
    """
    Object-level permission for Conversations
    """

    @classmethod
    def has_perm(cls, user, conversation):
        return ConversationMembers.objects.filter(conversation=conversation, user=user).exists()

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class MessagePermission(permissions.BasePermission):
    """
    Object-level permission for Messages
    """

    @classmethod
    def has_perm(cls, user, message):
        return ConversationMembers.objects.filter(conversation_id=message.conversation_id, user_id=user.id).exists()

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class MessageOwnerPermission(permissions.BasePermission):
    """
    Object-level permission for Messages Owner
    """

    @classmethod
    def has_perm(cls, user, message):
        return message.sender_id == user.id

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class ParentConversationPermission(permissions.BasePermission):
    """
    Object-level permission for Conversations when user if parent
    """

    @classmethod
    def has_perm(cls, user, conversation):
        return ConversationPermission.has_perm(user=user, conversation=conversation)
        # return (conversation.student.father_id == user.id) \
        #        or (conversation.student.mother_id == user.id)

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class TeacherConversationPermission(permissions.BasePermission):
    """
    Object-level permission for Conversations when user if Teacher
    """

    @classmethod
    def has_perm(cls, user, conversation):
        return ConversationPermission.has_perm(user=user, conversation=conversation)
        # return conversation.klass.owner_id == user.id

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


def create_conversation_permission(user, teacher_id, parent_id):
    if user.id != teacher_id and user.id != parent_id:
        return False

    try:
        parent = User.objects.get(id=parent_id)
        if not parent.is_parent:
            return False
    except User.DoesNotExist:
        raise exc.UserNotFoundException

    for child in parent.childes.all():
        for klass in child.joined_classes.all():
            if klass.owner_id == teacher_id:
                return True
    return False


class ParentChildPermission(permissions.BasePermission):
    """
    Object-level permission for parent's childes
    """

    @classmethod
    def has_perm(cls, user, child):
        return (child.mother and (user.id == child.mother_id)) \
               or (child.father and (user.id == child.father_id))

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class EditBadgePermission(permissions.BasePermission):
    """
    Object-level permission for class badges
    """

    # @classmethod
    # def has_perm(cls, user, badge):
    #     return ClassOwnerPermission.has_perm(user, badge.klass)
    @classmethod
    def has_perm(cls, user, badge, request):
        return ActionOnBadgeInsideClassPermission.has_perm(user, badge.klass, request)

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj, request)


class ViewContentPermission(permissions.BasePermission):
    """
    Object-level permission for parent's childes
    """

    @classmethod
    def has_perm(cls, user, content):
        if content.audience == 'A':
            return True
        if content.audience == 'T':
            return user.is_teacher
        if content.audience == 'P':
            return user.is_parent

        return False

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class ClassMembershipOwnerPermission(permissions.BasePermission):
    """
    Object-level permission to only allow owners of a class to edit his class's memberships
    Assumes the model instance has a `klass` attribute which has an `owner` attribute.
    """

    @classmethod
    def has_perm(cls, user, membership):
        return membership.klass.owner_id == user.id

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


# TODO: using raise inside permission class should be revised
class ActionOnStudentInsideClassPermission(permissions.BasePermission):

    @classmethod
    def has_perm(cls, user, klass, request):
        methods = {
            "POST": cls.has_create_perm(user=user, klass=klass),
            "PUT": cls.has_update_perm(user=user, klass=klass),
            "PATCH": cls.has_update_perm(user=user, klass=klass),
            "DELETE": cls.has_remove_perm(user=user, klass=klass),
            **{key: cls.has_view_perm(user=user, klass=klass) for key in permissions.SAFE_METHODS}
        }
        return methods[request.method]

    def has_object_permission(self, request, view, obj):
        return self.has_perm(user=request.user, klass=obj, request=request)

    @classmethod
    def has_create_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.add_student_permission

    @classmethod
    def has_update_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.edit_student_permission

    @classmethod
    def has_remove_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.remove_student_permission

    @classmethod
    def has_view_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        return ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)


# TODO: using raise inside permission class should be revised
class ActionOnPostInsideClassPermission(permissions.BasePermission):

    @classmethod
    def has_perm(cls, user, klass, post_type, request):
        post_types = {
            "S": "_story_",
            "A": "_announcement_",
        }
        methods = {
            "POST": cls.has_create_perm(user=user, klass=klass, post_type=post_types[post_type]),
            "PUT": cls.has_update_perm(user=user, klass=klass, post_type=post_types[post_type]),
            "PATCH": cls.has_update_perm(user=user, klass=klass, post_type=post_types[post_type]),
            "DELETE": cls.has_remove_perm(user=user, klass=klass, post_type=post_types[post_type]),
            **{key: cls.has_view_perm(user=user, klass=klass) for key in permissions.SAFE_METHODS}
        }
        return methods[request.method]

    def has_object_permission(self, request, view, obj):
        return self.has_perm(user=request.user, klass=obj, request=request)

    @classmethod
    def has_create_perm(cls, user, klass, post_type):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return getattr(co_teacher, "add" + post_type + "permission")

    @classmethod
    def has_update_perm(cls, user, klass, post_type):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return getattr(co_teacher, "edit" + post_type + "permission")

    @classmethod
    def has_remove_perm(cls, user, klass, post_type):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return getattr(co_teacher, "remove" + post_type + "permission")

    @classmethod
    def has_view_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        return ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)


# TODO: using raise inside permission class should be revised
class ActionOnBadgeInsideClassPermission(permissions.BasePermission):

    @classmethod
    def has_perm(cls, user, klass, request):
        methods = {
            "POST": cls.has_create_perm(user=user, klass=klass),
            "PUT": cls.has_update_perm(user=user, klass=klass),
            "PATCH": cls.has_update_perm(user=user, klass=klass),
            "DELETE": cls.has_remove_perm(user=user, klass=klass),
            **{key: cls.has_view_perm(user=user, klass=klass) for key in permissions.SAFE_METHODS}
        }
        return methods[request.method]

    def has_object_permission(self, request, view, obj):
        return self.has_perm(user=request.user, klass=obj, request=request)

    @classmethod
    def has_create_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.add_badge_permission

    @classmethod
    def has_assign_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.assign_badge_permission

    @classmethod
    def has_update_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.edit_badge_permission

    @classmethod
    def has_remove_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.remove_badge_permission

    @classmethod
    def has_view_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        return ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)


class ActionOnGroupsInsideClassPermission(permissions.BasePermission):

    @classmethod
    def has_perm(cls, user, klass, request):
        methods = {
            "POST": cls.has_create_perm(user=user, klass=klass),
            "PUT": cls.has_update_perm(user=user, klass=klass),
            "PATCH": cls.has_update_perm(user=user, klass=klass),
            "DELETE": cls.has_remove_perm(user=user, klass=klass),
            **{key: cls.has_view_perm(user=user, klass=klass) for key in permissions.SAFE_METHODS}
        }
        return methods[request.method]

    def has_object_permission(self, request, view, obj):
        return self.has_perm(user=request.user, klass=obj, request=request)

    @classmethod
    def has_create_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.add_group_permission

    @classmethod
    def has_update_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.edit_group_permission

    @classmethod
    def has_remove_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.remove_group_permission

    @classmethod
    def has_view_perm(cls, user, klass):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        return ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)


class BasedOnGroupObjectActionOnGroupsPermission(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return ActionOnGroupsInsideClassPermission.has_perm(
            user=request.user,
            klass=obj.klass,
            request=request
        )


# TODO: using raise inside permission class should be revised
class ClassCoTeacherPermission(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return self.has_perm(user=request.user, klass=obj)

    @classmethod
    def has_perm(cls, user, klass):
        co_teacher = ClassCoTeacherMembership.objects.filter(klass=klass, co_teacher=user)
        if not co_teacher.exists():
            raise exc.UserIsNotCoTeacherOfTheClass
        return True


# TODO: using raise inside permission class should be revised
class CoTeacherConversationPermission(permissions.BasePermission):

    @classmethod
    def has_perm(cls, user, klass, request):
        if ClassOwnerPermission.has_perm(user, klass):
            return True
        co_teacher = ClassCoTeacherMembership.get_class_co_teacher(user=user, klass=klass)
        return co_teacher.conversation_access_permission

    def has_object_permission(self, request, view, obj):
        return self.has_perm(user=request.user, klass=obj, request=request)


class ClassOwnerOrCoTeacherPermission(permissions.BasePermission):
    """
    Object-level permission to CoTeachers or Owner of ClassRoom to access it.
    """

    @classmethod
    def has_perm(cls, user, klass):
        co_teacher = ClassCoTeacherMembership.objects.filter(klass=klass, co_teacher=user)
        return klass.owner == user or co_teacher.exists()

    def has_object_permission(self, request, view, obj):
        return self.has_perm(request.user, obj)


class RelatedToStudentNotePermission(permissions.BasePermission):

    def has_object_permission(self, request, view, obj):
        if request.method not in permissions.SAFE_METHODS:
            return ActionOnGroupsInsideClassPermission.has_perm(
                user=request.user,
                klass=obj,
                request=request
            )
        else:
            return self.has_view_perm(user=request.user, klass=obj, request=request, view=view)

    @classmethod
    def has_view_perm(cls, user, klass, request, view):
        try:
            student = get_object_or_404(User.objects.all(), id=view.kwargs['student_id'])
        except:
            student = get_object_or_404(Note.objects.all(), id=view.kwargs['note_id']).student

        co_teacher = ClassCoTeacherMembership.objects.filter(klass=klass, co_teacher=user)

        permission = (klass.owner == user or
                      co_teacher.exists() or
                      cls.check_parents(student, user)
                      )
        return permission

    @staticmethod
    def check_parents(student, user):
        if (student.mother is not None and student.mother == user) or (
                student.father is not None and student.father == user):
            return True
        else:
            return False

