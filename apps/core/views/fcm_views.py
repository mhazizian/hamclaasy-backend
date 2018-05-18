from fcm_django.api.rest_framework import DeviceViewSetMixin, AuthorizedMixin
from fcm_django.models import FCMDevice
from rest_framework.viewsets import ModelViewSet

from apps.core.serializers import FCMDeviceSerializer


class FCMDeviceViewSet(DeviceViewSetMixin, ModelViewSet):
    queryset = FCMDevice.objects.all()
    serializer_class = FCMDeviceSerializer


class FCMDeviceAuthorizedViewSet(AuthorizedMixin, FCMDeviceViewSet):

    def create(self, request, *args, **kwargs):
        return super(FCMDeviceAuthorizedViewSet, self).create(request, *args, **kwargs)
