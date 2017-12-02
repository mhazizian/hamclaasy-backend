class AppException(Exception):
    def __init__(self, for_api=True):
        self.for_api = for_api


class InvalidPhoneNumberException(AppException):
    code = 1001
    message = 'Phone number is not valid'
    status = 400


class SmsServerNotRespondingException(AppException):
    code = 1002
    message = 'Sms Server is not responding'
    status = 503
