from fcm_django.api.rest_framework import DeviceViewSetMixin, AuthorizedMixin
from fcm_django.models import FCMDevice
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from apps.notification.models import delete_device_by_id
from .serializers import FCMDeviceSerializer, DeviceIDSerializer


class FCMDeviceViewSet(DeviceViewSetMixin, ModelViewSet):
    queryset = FCMDevice.objects.all()
    serializer_class = FCMDeviceSerializer


class FCMDeviceAuthorizedViewSet(AuthorizedMixin, FCMDeviceViewSet):

    def create(self, request, *args, **kwargs):
        return super(FCMDeviceAuthorizedViewSet, self).create(request, *args, **kwargs)


class UnregisterDeviceView(APIView):
    """
    API endpoint to  unregister devices related to user and given device_id
    """
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = DeviceIDSerializer

    def post(self, request, format=None):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        device_id = serializer.validated_data['device_id']
        if device_id:
            delete_device_by_id(self.request.user, device_id)

        return Response(status=status.HTTP_204_NO_CONTENT)
