import requests
from django.conf import settings
from rest_framework import serializers

from utils import exc


def validate_google_recapcha(recaptcha_response, raise_exception=True):
    if not recaptcha_response:
        if raise_exception:
            raise exc.InvalidRecapthcaException
        return False

    data = {
        'secret': settings.GOOGLE_RECAPTCHA_SECRET_KEY,
        'response': recaptcha_response
    }
    try:
        r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
    except requests.ConnectionError:
        raise exc.RecaptchaServerNotRespondingException

    result = r.json()

    if result['success']:
        return True
    else:
        if raise_exception:
            raise exc.InvalidRecapthcaException
        return False


class GoogleRecaptchaSerializer(serializers.Serializer):
    recaptcha_response = serializers.CharField()
