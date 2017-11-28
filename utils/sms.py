from .exceptions import AppError
from .error_codes import ErrorCode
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
            'message': unicode(code),
            'type': 2
        }
    )

    res = r.json()

    if res['status'] < 0:
        return True
    if res['status'] == 103 or res['status'] == 1 or res['status'] == 2:
        raise AppError(ErrorCode.PhoneNumber.invalid_number)
    if res['status'] == 15:
        raise AppError(ErrorCode.PhoneNumber.server_in_development)

    raise AppError(ErrorCode.PhoneNumber.server_is_busy)
