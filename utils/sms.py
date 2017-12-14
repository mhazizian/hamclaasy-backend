from utils import exc
from hamclassy import settings
import requests


def sms_send(mobile, code):
    r = requests.post(
        settings.SMS_SERVER_ADDR,
        {
            'username': settings.SMS_SERVER_USERNAME,
            'password': settings.SMS_SERVER_PASS,
            'mobile': mobile,
            'message': code,
            'type': 2
        }
    )

    res = r.json()
    status = res['status']

    if status < 0:
        return True

    # TODO: implement strategy to resend sms
    print('SMS response status code: {}'.format(status))
    print(r.text)

    if status == 103 or status == 1 or status == 2:
        raise exc.MobileInvalidException(False)
    if status == 15:
        raise exc.SmsServerNotRespondingException(False)

    raise exc.SmsServerNotRespondingException(False)
