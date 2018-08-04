from oauth2_provider.models import Application
from rest_framework import serializers

from utils import exc


def validate_oath_for_android(client_id, client_secret, raise_exception=True):
    if not client_id:
        if raise_exception:
            raise exc.InvalidRecapthcaException
        return False

    try:
        application = Application.objects.get(
            client_id=client_id,
            client_secret=client_secret,
            authorization_grant_type='password'
        )
        if application.name.find('android') != -1:
            return False

    except Application.DoesNotExist:
        pass

    if raise_exception:
        raise exc.InvalidRecapthcaException
    return False


class OauthAppSerializer(serializers.Serializer):
    client_id = serializers.CharField()
    client_secret = serializers.CharField()
