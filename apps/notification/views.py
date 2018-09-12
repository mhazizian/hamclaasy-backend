from django.utils import timezone
from fcm_django.api.rest_framework import DeviceViewSetMixin, AuthorizedMixin
from fcm_django.models import FCMDevice
from rest_framework import permissions, status, generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from apps.notification.models import delete_device_by_id
from django.conf import settings

from apps.notification.tasks import send_message_to_user
from apps.user.permissions import TeacherPermission
from apps.user.serializers import SendDataToOtherOwnDevicesSerializer
from utils import exc
from .serializers import FCMDeviceSerializer, DeviceIDSerializer


class FCMDeviceViewSet(DeviceViewSetMixin, ModelViewSet):
    queryset = FCMDevice.objects.all()
    serializer_class = FCMDeviceSerializer


class FCMDeviceAuthorizedViewSet(AuthorizedMixin, FCMDeviceViewSet):

    def create(self, request, *args, **kwargs):
        """
        API for registering fcm devices on server,
        we assume that on each mobile phone, only one person is registered at a time
        and will not allow multi client for a single device

        this decision is made so even attempting 'clear data' on android would not have much effects.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if FCMDevice.objects.filter(user=request.user).count() > settings.FCM_MAX_DEVICE_PER_USER:
            raise exc.TooManyDevicesException

        device_id = serializer.validated_data.get('device_id', None)
        # TODO: remove the following line:
        if (not device_id) or device_id == '0' or device_id == '':
            device_id = "invalid_{}".format(self.request.user.username)

        query_context = dict(
            device_id=device_id,
            type=serializer.validated_data['type'],
        )

        if FCMDevice.objects.filter(**query_context).exists():

            # update devices with new given registration_id
            devices = FCMDevice.objects.filter(**query_context)

            first_device = devices.first()
            FCMDevice.objects.filter(id=first_device.id).update(
                registration_id=serializer.validated_data['registration_id'],
                name=serializer.validated_data['name'],
                user=self.request.user,
                active=True,
                date_created=timezone.now()
            )
            devices.exclude(id=first_device.id).delete()

        else:
            # TODO : change following line to below: (also check for applying new device_id)
            # perform_create(serializer)
            serializer.save(
                user=self.request.user,
                active=True,
                device_id=device_id,
            )

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK, headers=headers)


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


class SendNotificationDataView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated, TeacherPermission)
    serializer_class = SendDataToOtherOwnDevicesSerializer

    def post(self, request, format=None):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data['data']
        [device_id] = serializer.validated_data['device_id']
        notification_data = dict(
            key="ClassViewData",
            data=data
        )
        user_id = self.request.user.id,
        send_message_to_user(user_id=user_id, excluded_device_ids=device_id, **notification_data)

        return Response(status=status.HTTP_204_NO_CONTENT)
