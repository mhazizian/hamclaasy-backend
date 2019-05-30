from utils import exc
from hamclassy import settings
import requests


def send_class_invite_code_sms(mobile, code):
    payload = {
        'username': settings.SMS_SERVER_USERNAME,
        'password': settings.SMS_SERVER_PASS,
        "line": settings.SMS_SERVER_LINE,
        'mobile': mobile,
        'message': '''سلام
از لینک زیر اپلیکیشن کلاسگرام را نصب کنید و با کد دعوت زیر در کلاس فرزندتان عضو شوید.
با احترام
معلم فرزندتان
کد دعوت به کلاس: {}
نصب:‌
cafebazaar.ir/app/?id=co.app_tech.hamkelasi

classgram.ir'''.format(code)
    }
    return sms_send(payload)


def send_signup_sms(mobile, code):
    payload = {
        'username': settings.SMS_SERVER_USERNAME,
        'password': settings.SMS_SERVER_PASS,
        "line": settings.SMS_SERVER_LINE,
        'mobile': mobile,
        "message": "لطفا جهت ورود به کلاسگرام از کد {} استفاده نمایید.".format(code)
    }
    return sms_send(payload)


def sms_send(payload):
    r = requests.post(
        settings.SMS_SERVER_ADDR,
        payload,
    )

    res = r.json()
    status = res['status']

    if status < 0:
        return True

    # TODO: implement strategy to resend sms
    print('SMS response status code: {}'.format(status))
    print(r.text)

    if status == 103 or status == 1 or status == 2:
        raise exc.MobileInvalidException
    if status == 15:
        raise exc.SmsServerNotRespondingException(False)

    raise exc.SmsServerNotRespondingException(False)
