class AppException(Exception):
    def __init__(self, for_api=True):
        self.for_api = for_api


class InvalidPhoneNumberException(AppException):
    message = 'Phone number is not valid'
