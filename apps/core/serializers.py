from rest_framework import serializers

from apps.notification.serializers import DeviceIDSerializer
from .models import FAQ


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ('question', 'answer', 'order',)


class LogoutSerializer(DeviceIDSerializer):
    pass
