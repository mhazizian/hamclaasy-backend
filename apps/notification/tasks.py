from __future__ import absolute_import, unicode_literals
from celery import shared_task
from fcm_django.models import FCMDevice


@shared_task
def send_message_to_user(user, **kwargs):
    return 100
    # devices = FCMDevice.objects.filter(user=user).all()
    # for device in devices:
    #     device.send_message(**kwargs)
