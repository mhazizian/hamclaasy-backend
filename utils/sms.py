from utils import app_exceptions
from hamclassy import settings
import requests


def send_validate_code(phone_number, code):
    # type: (str, str) -> bool
    r = requests.post(
        settings.SMS_SERVER_ADDR,
        {
            'username': settings.SMS_SERVER_USERNAME,
            'password': settings.SMS_SERVER_PASS,
            'mobile': phone_number,
            'message': code,
            'type': 2
        }
    )

    res = r.json()

    if res['status'] < 0:
        return True
    if res['status'] == 103 or res['status'] == 1 or res['status'] == 2:
        raise app_exceptions.InvalidPhoneNumberException
    if res['status'] == 15:
        raise app_exceptions.SmsServerNotRespondingException(for_api=False)

    raise app_exceptions.SmsServerNotRespondingException(for_api=False)
