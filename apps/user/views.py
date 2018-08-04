from django.contrib.auth import get_user_model
from django.conf import settings
from django.contrib.auth.models import update_last_login
from django.shortcuts import render

from rest_framework import permissions, status, generics
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.user.managers import normalize_mobile
from apps.user.permissions import ParentPermission, ParentChildPermission
from utils import exc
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

    def validate_mobile_number(self, serializer):
        response = dict(is_valid=False)

        activation_code = ActivationCode.get_valid_code(
            identity=normalize_mobile(serializer.validated_data['mobile']),
            code=serializer.validated_data['activation_code'],
            raise_exception=True
        )
        if activation_code:
            response['is_valid'] = True

        return response

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        response = self.validate_mobile_number(serializer)
        return Response(data=response, status=status.HTTP_200_OK)


class ValidateMobileActivationCodeWithRecapthaView(ValidateMobileActivationCodeView):
    serializer_class = ValidateMobileActivationCodeWithRecapthaSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        recaptcha_response = serializer.validated_data['recaptcha_response']
        validate_google_recapcha(recaptcha_response=recaptcha_response)

        response = self.validate_mobile_number(serializer)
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
            # 'code': mobile_reset_code.code,  # since we have no mail/sms server
        }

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
        return Response(status=status.HTTP_200_OK)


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
        return Response(status=status.HTTP_200_OK)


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
    permission_classes = (ParentChildPermission,)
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
    permission_classes = (ParentChildPermission,)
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
        context = dict(
            response_code=400,
            response_message="شماره تلفن وارد شده معتبر نمیباشد."
        )

        if request.POST['phone_number']:
            try:
                user = User.objects.get(friend_invite_code=invite_code)
                UserInvitations.create(
                    user=user,
                    mobile_number=normalize_mobile(request.POST['phone_number'])
                )
                context['response_code'] = 200

            except User.DoesNotExist:
                context['response_message'] = "کد دعوت وارد شده معتبر نیست."
            except exc.AppException as e:
                context['response_message'] = e.message

        return render(request, 'user/invite_response.html', context=context)
