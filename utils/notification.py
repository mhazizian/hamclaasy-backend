from fcm_django.models import FCMDevice


def send_message_to_user(user, **kwargs):
    devices = FCMDevice.objects.filter(user=user).all()
    for device in devices:
        device.send_message(**kwargs)
