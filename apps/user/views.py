from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from oauth2_provider.contrib.rest_framework import TokenHasScope
from rest_framework.views import APIView

from .serializers import UserSerializer, GroupSerializer, SignUpSerializer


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


class SignUpView(APIView):
    """
    API endpoint for signup
    """
    permission_classes = (permissions.AllowAny,)

    def post(self, request, format=None):
        serializer = SignUpSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
