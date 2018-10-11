from fcm_django.api.rest_framework import DeviceSerializerMixin
from fcm_django.models import FCMDevice
from rest_framework import serializers


class FCMDeviceSerializer(serializers.ModelSerializer):
    class Meta(DeviceSerializerMixin.Meta):
        model = FCMDevice

        extra_kwargs = {"id": {"read_only": False, "required": False}}


class DeviceIDSerializer(serializers.Serializer):
    device_id = serializers.CharField(default=None, allow_null=True, required=False)

class SendDataToOtherOwnDevicesSerializer(serializers.Serializer):
    device_id = serializers.CharField(write_only=True)
    data = serializers.JSONField()
