from rest_framework.generics import UpdateAPIView

from apps.notification.serializers import UserDeviceSerializer


class UpdateUserDevice(UpdateAPIView):
    serializer_class = UserDeviceSerializer
