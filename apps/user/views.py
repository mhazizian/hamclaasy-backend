from itertools import chain

from django.contrib.auth import get_user_model
from django.conf import settings
from django.contrib.auth.models import update_last_login
from django.shortcuts import render, get_object_or_404

from rest_framework import permissions, status, generics
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.conversation.models import ConversationMembers
from apps.badge.models import UserBadge
from apps.badge.serializers import BadgeRelationForStudentSerializer
from apps.post.models import Post
from apps.post.serializers import ParentPostSerializer
from apps.user.managers import normalize_mobile
from apps.user.permissions import ParentPermission, ParentChildPermission
from utils import exc
from utils.exc import AppException
from utils.recaptcha import validate_google_recapcha
from .serializers import UserSerializer, SignUpSerializer, BaseUserSerializer, \
    MobileResetPasswordSerializer, ChangePasswordSerializer, ProfileSerializer, \
    ChildSerializer, UserUnreadCountSerializer, ChildUnreadCountSerializer, UserGuideStateSerializer, UserIdSerializer, \
    ValidateMobileActivationCodeSerializer, ValidateMobileActivationCodeWithRecapthaSerializer
from .models import User, ActivationCode, MobileResetCode, UserInvitations

from utils import exc


class AlreadyRegisteredView(APIView):
    """
    API endpoint for already mobile registered
    """
    permission_classes = (permissions.AllowAny,)

    def get(self, request, mobile, format=None):
        data = {
            'already_registered': get_user_model().already_registered(mobile)
        }
        return Response(data=data, status=status.HTTP_200_OK)


class MobileActivationCodeView(APIView):
    """
    API endpoint for send mobile activation code
    """
    permission_classes = (permissions.AllowAny,)

    def post(self, request, mobile, format=None):
        normalized_mobile = normalize_mobile(mobile)

        if User.objects.filter(mobile=normalized_mobile).exists():
            raise exc.MobileAlreadyTakenException

        activation_code, created = ActivationCode.objects.get_or_create(identity=normalized_mobile)
        if not created:
            if activation_code.has_regenerate_permission():
                activation_code.regenerate()
            else:
                raise exc.VerificationCodeTooManyException

        response = {
            'mobile': activation_code.identity,
            'expires_at': activation_code.get_expiration_date_time(),
            'regeneration_interval': activation_code.min_regeneration_interval.seconds
        }
        if settings.DEBUG:
            response['code'] = activation_code.code  # since we have no mail/sms server

        activation_code.send_via_sms()
        return Response(data=response, status=status.HTTP_200_OK)


class ValidateMobileActivationCodeView(GenericAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = ValidateMobileActivationCodeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        response = dict(is_valid=False)

        activation_code = ActivationCode.get_valid_code(
            identity=normalize_mobile(serializer.validated_data['mobile']),
            code=serializer.validated_data['activation_code'],
            raise_exception=True
        )
        if activation_code:
            response['is_valid'] = True

        return Response(data=response, status=status.HTTP_200_OK)


class SignUpView(generics.CreateAPIView):
    """
    API endpoint for signup
    """
    permission_classes = (permissions.AllowAny,)
    serializer_class = SignUpSerializer


class MobileResetPasswordCodeView(APIView):
    """
    API endpoint for get reset password code via mobile
    """
    permission_classes = (permissions.AllowAny,)

    def post(self, request, mobile, format=None):
        normalized_mobile = normalize_mobile(mobile)

        if not User.objects.filter(mobile=normalized_mobile).exists():
            raise exc.UserNotFoundException

        mobile_reset_code, created = MobileResetCode.objects.get_or_create(identity=normalized_mobile)
        if not created:
            if mobile_reset_code.has_regenerate_permission():
                mobile_reset_code.regenerate()
            else:
                raise exc.VerificationCodeTooManyException

        response = {
            'mobile': mobile_reset_code.identity,
            'expires_at': mobile_reset_code.get_expiration_date_time(),
            'regeneration_interval': mobile_reset_code.min_regeneration_interval.seconds
        }
        if settings.DEBUG:
            response['code'] = mobile_reset_code.code  # since we have no mail/sms server

        mobile_reset_code.send_via_sms()
        return Response(data=response, status=status.HTTP_200_OK)


class MobileResetPasswordView(generics.UpdateAPIView):
    """
    API endpoint for reset password via mobile
    """
    permission_classes = (permissions.AllowAny,)
    serializer_class = MobileResetPasswordSerializer

    def put(self, request, format=None, *args, **kwargs):
        data = request.data
        serializer = self.get_serializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        User.reset_password(
            mobile=data['mobile'],
            password=data['password'],
            code=data['code'],
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(generics.UpdateAPIView):
    """
    API endpoint for change password
    """
    serializer_class = ChangePasswordSerializer

    def put(self, request, format=None, *args, **kwargs):
        data = request.data
        serializer = self.get_serializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        request.user.change_password(
            current_password=data['current_password'],
            new_password=data['new_password'],
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update profile
    """
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class SelfView(generics.RetrieveAPIView):
    """
    Get information about the owner of the access_token.
    """
    serializer_class = ProfileSerializer

    def get_object(self):
        user = self.request.user
        update_last_login(None, user)
        return user


class ChildesView(generics.ListAPIView):
    """
    API endpoint for getting list of childes.
    """
    permission_classes = (ParentPermission,)
    serializer_class = ChildSerializer

    def get_queryset(self):
        user = self.request.user
        return user.childes.all().order_by('first_name')

    def perform_create(self, serializer):
        serializer.save(parent=self.request.user)
        # parent =
        # child = parent.create_child(**serializer.validated_data)


class ChildesDetail(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a child instance.
    """
    permission_classes = (ParentPermission, ParentChildPermission,)
    serializer_class = ChildSerializer
    queryset = User.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'


class UnreadCountView(generics.RetrieveAPIView):
    """
    Get user's unread counts
    """
    permission_classes = (IsAuthenticated,)
    serializer_class = UserUnreadCountSerializer

    def get_object(self):
        return self.request.user


class ChildUnreadCountView(generics.RetrieveUpdateDestroyAPIView):
    """
    Get child's unread counts
    """
    permission_classes = (ParentPermission, ParentChildPermission,)
    serializer_class = ChildUnreadCountSerializer
    queryset = User.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'


class UserGuideModifieView(APIView):
    """
    API endpoint for changing user-guide seen status
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UserGuideStateSerializer

    def put(self, request, format=None):
        serializer = UserGuideStateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        type = serializer.validated_data['type']
        action = serializer.validated_data['seen_status']

        self.request.user.update_user_guide_state(intro_type=type, action=action)

        return Response(status=status.HTTP_204_NO_CONTENT)


class UserInfoView(APIView):
    """
    get list of users with their information
    """
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, format=None):
        # TODO : restrict access for this api
        serializer = UserIdSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            users_id_list = [int(x) for x in serializer.validated_data['ids']]
        except ValueError:
            raise exc.ParametersIsNotValidException

        queryset = User.objects.filter(id__in=users_id_list)

        return Response(
            data=BaseUserSerializer(queryset, many=True).data,
            status=status.HTTP_200_OK
        )


class ParentFeed(generics.ListAPIView):
    """
    Parents get 30 recent feeds
    """
    permission_classes = (ParentPermission, ParentChildPermission)
    queryset = User.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'child_id'

    def get_post_serializer(self, post):
        self.serializer_class = ParentPostSerializer
        return self.get_serializer(post)

    def list(self, request, *args, **kwargs):
        child = self.get_object()
        klasses = child.joined_classes.all()

        posts = list(Post.objects.all().filter(klass_id__in=klasses).order_by("create_date"))
        badges = list(UserBadge.objects.all().filter(user=child).order_by("assign_date"))

        # merging and sorting posts and badges by their assign date and create date
        queryset = list()

        for i in range(0, len(posts) + len(badges)):
            if len(posts) == 0:
                queryset.insert(i, badges.pop(0))
            elif len(badges) == 0:
                queryset.insert(i, posts.pop(0))
            elif posts[len(posts) - 1].create_date >= badges[len(badges) - 1].assign_date:
                queryset.insert(i, badges.pop(0))
            else:
                queryset.insert(i, posts.pop(0))

        print(queryset)

        # pagination process
        page = self.paginate_queryset(queryset)
        if page is not None:
            data = []
            for feed in page:
                if feed.__class__.__name__ == "Post":
                    print(feed.create_date)
                    serializer = self.get_post_serializer(feed)
                    data.append({
                        "type": feed.type,
                        **serializer.data
                    })
                if feed.__class__.__name__ == "UserBadge":
                    print(feed.assign_date)
                    serializer = BadgeRelationForStudentSerializer(feed)
                    data.append({
                        "type": "B",
                        **serializer.data
                    })
            return self.get_paginated_response(data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


def invite_friends(request, invite_code):
    if request.method == 'GET':
        context = dict(
            is_valid=True,
            invite_code=invite_code
        )

        try:
            user = User.objects.get(friend_invite_code=invite_code)
            context['user'] = user
        except User.DoesNotExist:
            context['is_valid'] = False

        return render(request, 'user/invite.html', context=context)

    if request.method == 'POST':
        context = dict(response_code=exc.MobileInvalidException.code)

        if request.POST['phone_number']:
            try:
                user = User.objects.get(friend_invite_code=invite_code)
                UserInvitations.create(
                    user=user,
                    mobile_number=normalize_mobile(request.POST['phone_number'])
                )
                context['response_code'] = 200

            except User.DoesNotExist:
                context['response_code'] = exc.InvalidInviteCodeException.code
            except exc.AppException as e:
                context['response_code'] = e.code

        return render(request, 'user/invite_response.html', context=context)


class ParentUnreadCountMismatch(APIView):
    permission_classes = (IsAuthenticated, ParentChildPermission)

    def get(self, request, *args, **kwargs):
        child = self.get_child()
        unread_count = ConversationMembers.calculate_parent_unread_count(self.request.user, child)
        if child.mother == self.request.user:
            child.new_message_count_for_mother = unread_count
        else:
            child.new_message_count_for_father = unread_count
        child.save()
        return Response(status=204)

    def get_child(self):
        child = get_object_or_404(User, id=self.kwargs['child_id'])
        self.check_object_permissions(self.request, child)
        return child
