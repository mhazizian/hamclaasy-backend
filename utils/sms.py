from .exceptions import AppError
from .error_codes import ErrorCode
import requests


def send_validate_code(phone_number, code):
    # type: (str, str) -> bool
    r = requests.post(
        "http://sms.3300.ir/services/wsSend.ashx",
        {
            'username': 'nbwa12826',
            'password': '260916',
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