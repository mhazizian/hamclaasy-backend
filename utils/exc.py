class AppException(Exception):
    code = 0
    message = ''
    status = 0

    def __init__(self, for_api=True, message='', status=0):
        self.for_api = for_api
        if message:
            self.message = message
        if status:
            self.status = status

    def __str__(self):
        return '{}-{}'.format(self.code, self.message)


class UsernameAlreadyTakenException(AppException):
    code = 1001
    message = 'That username is already taken'
    status = 409


class MobileAlreadyTakenException(AppException):
    code = 1002
    message = 'That mobile is already taken'
    status = 409


class EmailAlreadyTakenException(AppException):
    code = 1003
    message = 'That email is already taken'
    status = 409


class MobileInvalidException(AppException):
    code = 1004
    message = 'The mobile number is not valid'
    status = 400


class EmailInvalidException(AppException):
    code = 1005
    message = 'The email is not valid'
    status = 400


class SmsServerNotRespondingException(AppException):
    code = 1006
    message = 'Sms Server is not responding'
    status = 503


class ActivationCodeIsNotValidException(AppException):
    code = 1007
    message = "Given activation code isn't valid."
    status = 404


class ActivationCodeIsExpiredException(AppException):
    code = 1014
    message = "Given activation is expired."
    status = 404


class UserShouldBeStudentException(AppException):
    code = 1008
    message = 'Only students can access this field'
    status = 403


class StudentIsNotInClassException(AppException):
    code = 1009
    message = "Student has not joined the class"
    status = 400


class UserGenderDoenNotMatchWithClassException(AppException):
    code = 1010
    message = "student gender doesn't match with class gender"
    status = 400


class UserIsNotStudentException(AppException):
    code = 1011
    message = "given user isn't registered as student"
    status = 400


class ClassNotFoundException(AppException):
    code = 1012
    message = "Class not found."
    status = 404


class UserNotFoundException(AppException):
    code = 1013
    message = "User not found."
    status = 404


class UpdateClassInfoDeniedPermission(AppException):
    code = 1014
    message = "Can't update class basic information when there are some students inside it."
    status = 403


class BacktoryException(AppException):
    code = 1015
    message = "Backtory exception"
    status = 400


class NullFilesRequestException(AppException):
    code = 1016
    message = "Null request for upload"
    status = 400


class MemberNotFoundException(AppException):
    code = 1017
    message = "Given user is not a member of requested group"
    status = 404
