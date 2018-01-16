from rest_framework import serializers

from .models import UserDevice


class UserDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserDevice
        fields = ('user', 'device_id', 'device_name', 'fcm_token', )
