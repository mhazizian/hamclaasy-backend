from fcm_django.api.rest_framework import DeviceSerializerMixin
from fcm_django.models import FCMDevice
from rest_framework import serializers

from .models import FAQ


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ('question', 'answer', 'order',)


class FCMDeviceSerializer(serializers.ModelSerializer):
    class Meta(DeviceSerializerMixin.Meta):
        model = FCMDevice

        extra_kwargs = {"id": {"read_only": False, "required": False}}
