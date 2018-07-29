import requests
from django.conf import settings

from utils import exc


def validate_google_recapcha(recaptcha_response, raise_exception=True):
    data = {
        'secret': settings.GOOGLE_RECAPTCHA_SECRET_KEY,
        'response': recaptcha_response
    }
    r = requests.post('https://www.google.com/recaptcha/api/siteverify', data=data)
    result = r.json()

    if result['success']:
        return True
    else:
        if raise_exception:
            raise exc.InvalidRecapthcaException
        return False
