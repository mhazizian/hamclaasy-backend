from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from rest_framework import viewsets, permissions, status, generics
from rest_framework.response import Response
from oauth2_provider.contrib.rest_framework import TokenHasScope
from rest_framework.views import APIView

from apps.user.permissions import ParentPermission
from .serializers import UserSerializer, GroupSerializer, SignUpSerializer, \
    BaseUserSerializer
from .models import User, ActivationCode


class UserViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """
    # permission_classes = [permissions.IsAuthenticated, TokenHasReadWriteScope]
    queryset = get_user_model().objects.all().order_by('-create_date')
    serializer_class = UserSerializer


class GroupViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows groups to be viewed or edited.
    """
    permission_classes = [permissions.IsAuthenticated, TokenHasScope]
    required_scopes = ['groups']
    queryset = Group.objects.all()
    serializer_class = GroupSerializer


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


class MobileVerificationView(APIView):
    """
    API endpoint for mobile verification
    """
    permission_classes = (permissions.AllowAny,)

    def post(self, request, mobile, format=None):
        activation_code, created = ActivationCode.objects.get_or_create(identity=mobile)
        if not created:
            if activation_code.has_regenerate_permission():
                activation_code.regenerate()
            else:
                return Response(status=status.HTTP_429_TOO_MANY_REQUESTS)

        expires_at = activation_code.get_expiration_date_time()
        response = {
            'mobile': mobile,
            'expires_at': expires_at,
            # 'code': activation_code.code,  # since we have no mail/sms server
        }

        activation_code.send_via_sms()
        return Response(data=response, status=status.HTTP_200_OK)


class SignUpView(generics.CreateAPIView):
    """
    API endpoint for signup
    """
    permission_classes = (permissions.AllowAny,)
    serializer_class = SignUpSerializer


class ChildesView(generics.ListCreateAPIView):
    """
    API endpoint for creating new child.
    """
    permission_classes = (ParentPermission,)
    serializer_class = BaseUserSerializer

    def get_queryset(self):
        user = self.request.user
        return user.childes.all()

    def perform_create(self, serializer):
        parent = self.request.user
        child = parent.create_child(**serializer.validated_data)


class SelfView(generics.RetrieveAPIView):
    """
    Get information about the owner of the access_token.
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

