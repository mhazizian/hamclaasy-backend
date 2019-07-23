from django.db.models import Q
from rest_framework import generics, status, exceptions, permissions
from rest_framework.generics import get_object_or_404, GenericAPIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.badge.models import UserBadge, Badge
from apps.badge.serializers import BadgeCountsForStudentSerializer, UseBadgeSerializer
from apps.conversation.models import Conversation
from apps.conversation.serializers import ConversationSerializerNew
from apps.group.models import Group
from apps.group.serializers import GroupListSerializer, TeacherGroupSerializer
from apps.school.models import JoinRequestSchool
from apps.school.serializers import SchoolInfoSerializer
from apps.user.serializers import StudentSerializer
from apps.tasks.models import TaskStudent, Task
from apps.tasks.serializers import TeacherTakSerializer
from apps.note.models import Note
from apps.note.serializers import SimpleNoteSerializer
from apps.post.serializers import BasePostSerializer

from ..serializers import TeacherClassSerializer, TeacherClassDetailSerializer, \
    ClassStudentSerializer, CreateStudentSerializer, StudentInfoSerializer, ClassUnreadCountSerializer, \
    CoTeacherSerializer, serializer_data, get_co_teacher_permissions
from apps.user.permissions import TeacherPermission, ClassOwnerPermission, \
    ActionOnStudentInsideClassPermission, ClassDetailPermission, ClassOwnerOrCoTeacherPermission

from ..models import Class, ClassJoinMethod, ClassStudentMembership, ClassCoTeacherMembership
from apps.post.models import Post
from django.http import JsonResponse
from utils import exc


class TeacherClassListCreate(generics.ListCreateAPIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = (TeacherPermission,)
    serializer_class = TeacherClassSerializer

    def get_queryset(self):
        user = self.request.user
        klasses = Class.objects.filter(Q(owner=user) | Q(co_teachers__exact=user)).distinct()
        return klasses.order_by("-create_date")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TeacherClassDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a class instance.
    """
    permission_classes = (TeacherPermission, ClassDetailPermission)
    serializer_class = TeacherClassDetailSerializer
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if self.request.user == instance.owner:
            permissions = None
        else:
            co_teacher_membership = ClassCoTeacherMembership.objects.get(co_teacher=self.request.user, klass=instance)
            permissions = get_co_teacher_permissions(co_teacher_membership)
            print(permissions)
        serializer = self.get_serializer(instance)
        # serializer.is_valid(raise_exception=True)
        data = serializer.data
        data.update({'permissions': permissions})
        return Response(data)

    def perform_update(self, serializer):
        """
        update class basic info only when there is no student inside it.
        """
        klass = self.get_object()
        if klass.students.count() != 0:
            raise exc.UpdateClassInfoDeniedPermission

        if 'gender' in serializer.validated_data and klass.gender != serializer.validated_data['gender']:
            banner = Class.objects.get_banner_file(
                gender=serializer.validated_data['gender'],
                is_test_class=klass.is_test_class
            )
            serializer.save(banner=banner)
            pass

        serializer.save()

    def perform_destroy(self, instance):
        instance.delete()


class TeacherClassUnreadCount(generics.RetrieveAPIView):
    """
    Retrieve, unread_counts of given class.
    """
    permission_classes = (TeacherPermission, ClassOwnerPermission)
    serializer_class = ClassUnreadCountSerializer
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'


class TeacherStatisticPost(generics.RetrieveAPIView):
    permission_classes = (TeacherPermission, ClassOwnerOrCoTeacherPermission)
    queryset = Class.objects.all()
    lookup_field = "id"
    lookup_url_kwarg = 'class_id'

    def get(self, request, *arg, **kwargs):
        # klass = self.get_object()
        klass = Class.objects.get_object_or_404(id=self.kwargs['class_id'])
        print(klass.id)
        response = Post.post_count_last7days(klass)
        return JsonResponse(response, safe=False)


class ClassMembershipRequestView(GenericAPIView):
    """
    Accept student or Decline them

    class_id and student_id should be presented in requested endpoint
    """
    permission_classes = (TeacherPermission, ClassOwnerPermission)
    queryset = Class.objects.all()
    serializer_class = ClassStudentSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_pending_student(self):
        student = get_object_or_404(
            self.get_object().pending_students.all(),
            id=self.kwargs['student_id'],
        )
        return student

    def post(self, request, *args, **kwargs):
        klass = self.get_object()
        student = self.get_pending_student()

        klass.accept_student(student)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def delete(self, request, *args, **kwargs):
        klass = self.get_object()
        student = self.get_pending_student()

        klass.decline_student(student)
        return Response(status=status.HTTP_204_NO_CONTENT)


class StudentProfile(GenericAPIView):
    """
    View Student profile inside given class
    profile include student's badges and groups which he is a member of them
    """
    permission_classes = (TeacherPermission,)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_student(self):
        student = get_object_or_404(
            self.get_object().students.all(),
            id=self.kwargs['student_id'],
        )
        return student

    def get(self, request, *args, **kwargs):
        student = self.get_student()

        badges = UserBadge.get_badge_count(
            klass_id=self.kwargs['class_id'],
            student_id=self.kwargs['student_id'],
        )

        # TODO: check ordering of following queryset
        groups = student.joined_groups.filter(klass_id=self.kwargs['class_id'])

        return Response(
            {
                "student": StudentSerializer(student).data,
                "badges_by_count": BadgeCountsForStudentSerializer(badges, many=True).data,
                "groups": GroupListSerializer(groups, many=True).data
            }
        )


class StudentProfileTest(GenericAPIView):
    """
    View Student profile inside given class
    profile include student's badges and groups which he is a member of them
    """
    permission_classes = (TeacherPermission,ClassOwnerOrCoTeacherPermission)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get_student(self):
        student = get_object_or_404(
            self.get_object().students.all(),
            id=self.kwargs['student_id'],
        )
        return student

    def get(self, request, *args, **kwargs):
        student = self.get_student()

        badges = UserBadge.objects.filter(
            klass_id=self.kwargs['class_id'],
            user_id=self.kwargs['student_id'],
        )
        groups = student.joined_groups.filter(klass_id=self.kwargs['class_id']).distinct().count()
        done_task_count, not_done_task_count = TaskStudent.student_task_status_count(student,
                                                                                     klass_id=self.kwargs['class_id'])
        note_count = Note.objects.filter(klass_id=self.kwargs['class_id'], student=student).distinct().count()
        return Response(
            {
                "student": StudentSerializer(student).data,
                "badges": badges.count(),
                "groups": groups,
                "done_task": done_task_count,
                "not_done_task": not_done_task_count,
                "notes": note_count,
            }
        )


class StudentBadges(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    queryset = UserBadge.objects.all()
    serializer_class = UseBadgeSerializer

    def get_queryset(self):
        klass_id = self.kwargs['class_id']
        klass = get_object_or_404(Class, id=klass_id)
        self.check_object_permissions(self.request, klass)
        student_id = self.kwargs['student_id']
        return UserBadge.objects.filter(user_id=student_id, klass=klass).distinct()
    #
    # def get_serializer_context(self):
    #     return {'student_id':self.kwargs['student_id'], 'klass_id':self.kwargs['class_id']}


class StudentNotes(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    queryset = Note.objects.all()
    serializer_class = SimpleNoteSerializer

    def get_queryset(self):
        klass_id = self.kwargs['class_id']
        klass = get_object_or_404(Class, id=klass_id)
        self.check_object_permissions(self.request, klass)
        student_id = self.kwargs['student_id']
        return Note.objects.filter(student_id=student_id, klass=klass)


class StudentTasks(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    queryset = Task.objects.all()
    serializer_class = TeacherTakSerializer

    def get_queryset(self):
        klass_id = self.kwargs['class_id']
        klass = get_object_or_404(Class, id=klass_id)
        self.check_object_permissions(self.request, klass)
        student_id = self.kwargs['student_id']
        return Task.objects.filter(klass=klass, taskstudent__task__students__id=student_id).distinct()

    def get_serializer_context(self):
        return {'student_id': self.kwargs['student_id']}


class StudentGroups(generics.ListAPIView):
    permission_classes = (IsAuthenticated, ClassOwnerOrCoTeacherPermission)
    queryset = Group.objects.all()
    serializer_class = TeacherGroupSerializer

    def get_queryset(self):
        klass_id = self.kwargs['class_id']
        klass = get_object_or_404(Class, id=klass_id)
        self.check_object_permissions(self.request, klass)
        student_id = self.kwargs['student_id']
        return Group.objects.filter(klass=klass, groupmembership__group__members__id=student_id).distinct()


class CreateStudentView(generics.CreateAPIView):
    """
    for creating new student inside of class
    only accepts POST.
    """
    permission_classes = (
        TeacherPermission,
        ActionOnStudentInsideClassPermission
    )
    serializer_class = CreateStudentSerializer
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def perform_create(self, serializer):
        serializer.save(
            klass=self.get_object(),
            join_method=ClassJoinMethod.BY_TEACHER.value
        )


class StudentDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, Update or Delete a ClassStudentMembership object.
    """
    permission_classes = (TeacherPermission, ActionOnStudentInsideClassPermission)
    serializer_class = StudentInfoSerializer

    def get_object(self):
        obj = get_object_or_404(
            ClassStudentMembership.objects.all(),
            klass_id=self.kwargs['class_id'],
            student_id=self.kwargs['student_id'],
        )

        self.check_object_permissions(self.request, obj.klass)
        return obj

    def perform_update(self, serializer):
        obj = self.get_object()
        if obj.mother and 'mother_mobile' in serializer.validated_data:
            raise exc.StudentAlreadyHasMotherException

        if obj.father and 'father_mobile' in serializer.validated_data:
            raise exc.StudentAlreadyHasFatherException

        serializer.save()


class CoTeacherListCreateView(generics.ListCreateAPIView):
    """
    Creates a co-teacher or returnes list of class's co-teachers.
    get_object method returnes Class object
    """
    permission_classes = (TeacherPermission, ClassOwnerPermission)
    serializer_class = CoTeacherSerializer

    def perform_create(self, serializer):
        serializer.save(
            klass=self.get_object(),
        )

    def get_co_teacher_membership(self):
        co_teacher_membership = get_object_or_404(
            ClassCoTeacherMembership.objects.all(),
            id=self.kwargs['class_id']
        )

        if ClassOwnerPermission.has_perm(self.request.user, klass=self.get_object()):
            return co_teacher_membership

        raise exceptions.PermissionDenied()

    def get_queryset(self):
        instances = ClassCoTeacherMembership.objects.all().filter(klass_id=self.kwargs['class_id'])

        return [serializer_data(instance) for instance in instances]

    def get_object(self):
        klass = get_object_or_404(
            Class.objects.all(),
            id=self.kwargs['class_id']
        )

        self.check_object_permissions(self.request, klass)
        return klass


class CoTeacherDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, Update or Delete a ClassCoTeacherMembership object.
    """
    permission_classes = (TeacherPermission, ClassOwnerPermission)
    serializer_class = CoTeacherSerializer

    def get_object(self):
        obj = get_object_or_404(
            ClassCoTeacherMembership.objects.all(),
            klass_id=self.kwargs['class_id'],
            co_teacher_id=self.kwargs['co_teacher_id'],
        )

        if (self.request.method == "DELETE" or
            self.request.method in permissions.SAFE_METHODS) and \
                self.request.user == obj.co_teacher:
            return obj

        self.check_object_permissions(self.request, obj.klass)
        return obj

    def retrieve(self, request, *args, **kwargs):
        instance = serializer_data(self.get_object())
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def perform_destroy(self, instance):
        co_teacher_membership = self.get_object()
        if co_teacher_membership.conversation_access_permission:
            Conversation.objects.delete_klass_co_teacher_conversation(
                co_teacher=co_teacher_membership.co_teacher,
                klass=co_teacher_membership.klass
            )

        instance.delete()


class ClassSchoolStatus(generics.GenericAPIView):
    """
    status=2 : class has already joined to a school
    status=1 : class has already requested to join to a school
    status=0 : class doesn't have any join request
    """
    permission_classes = (TeacherPermission,)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get(self, request, *args, **kwargs):
        klass = self.get_object()
        if klass.school:
            data = {
                'status': 2,
                'school': SchoolInfoSerializer(klass.school).data
            }
        else:
            join_req = JoinRequestSchool.objects.filter(klass_id=klass.id)
            if join_req:
                data = {
                    'status': 1,
                    'school': SchoolInfoSerializer(join_req.first().school).data
                }
            else:
                data = {
                    'status': 0,
                }

        return Response(
            data=data,
            status=status.HTTP_200_OK
        )


class TeacherFeed(generics.ListAPIView):
    """
    teacher will give feed about new message,count of story liked, and count of parent added to my classroom
    """
    permission_classes = (TeacherPermission, ClassOwnerOrCoTeacherPermission)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def list(self, request, *args, **kwargs):
        klass = self.get_object()
        new_message_count = klass.new_message_count
        klass_conversations = Conversation.objects.filter(klass=klass)
        if klass_conversations.exists():
            new_messages = ConversationSerializerNew(
                klass_conversations,
                context={'request': request},
                many=True
            ).data
        else:
            new_messages = []

        teacher_post_in_klass = Post.objects.filter(writer=request.user, klass=klass)
        if teacher_post_in_klass.exists():
            teacher_post_in_klass_serializer = BasePostSerializer(
                teacher_post_in_klass, context={'request': request},
                many=True
            ).data
        else:
            teacher_post_in_klass_serializer = []

        last_seen_feed = request.user.last_seen_feed
        if last_seen_feed:
            new_parents_joined_count = ClassStudentMembership.objects.filter(
                klass_id=klass,
                joined_date__gt=last_seen_feed
            ).count()
        else:
            new_parents_joined_count = ClassStudentMembership.objects.filter(
                klass_id=klass,
            ).count()

        user = request.user
        user.update_last_seen_feed()

        return Response({
            "new_post_count": new_message_count,
            "conversation": new_messages,
            "teachers_post": teacher_post_in_klass_serializer,
            "new_parents_join_count": new_parents_joined_count
        })


class UpdateOrDeletePinnedPost(generics.DestroyAPIView, generics.UpdateAPIView):
    """
      teacher can remove/update a pinned post for classroom.
    """
    permission_classes = (TeacherPermission, ClassOwnerOrCoTeacherPermission)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'

    def get_post(self):
        post_id = self.kwargs['post_id']
        post = get_object_or_404(Post, id=post_id)
        return post

    def post(self, request, *args, **kwargs):
        post = self.get_post()
        klass = post.klass
        self.check_object_permissions(request, klass)
        klass.pinned_post = post
        klass.save()
        data = BasePostSerializer(klass.pinned_post, context={'request': request}).data
        return Response(data, status=200)

    def delete(self, request, *args, **kwargs):
        post = self.get_post()
        klass = post.klass
        self.check_object_permissions(request, klass)
        klass.pinned_post = None
        klass.save()
        return Response(status=204)


class RetrievePinnedPost(generics.RetrieveAPIView):
    """
    retrieve post that is pinned in a specific class
    """
    permission_classes = (TeacherPermission, ClassOwnerOrCoTeacherPermission)
    queryset = Class.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'class_id'

    def get(self, request, *args, **kwargs):
        klass = self.get_object()
        if klass.pinned_post:
            data = BasePostSerializer(klass.pinned_post, context={'request': request}).data
            return Response(data=data, status=200)
        else:
            return Response(status=204)
