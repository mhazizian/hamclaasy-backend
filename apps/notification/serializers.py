from fcm_django.api.rest_framework import DeviceSerializerMixin, UniqueRegistrationSerializerMixin
from fcm_django.models import FCMDevice
from rest_framework import serializers


class FCMDeviceSerializer(serializers.ModelSerializer, UniqueRegistrationSerializerMixin):
    class Meta(DeviceSerializerMixin.Meta):
        model = FCMDevice

        extra_kwargs = {"id": {"read_only": False, "required": False}}

