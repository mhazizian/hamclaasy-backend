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


class VerificationCodeTooManyException(AppException):
    code = 1007
    message = 'Verification code too many request'
    status = 429


class VerificationCodeIsNotValidException(AppException):
    code = 1008
    message = "Given verification code isn't valid"
    status = 404


class VerificationCodeIsExpiredException(AppException):
    code = 1009
    message = "Given verification code is expired"
    status = 410


class VerificationCodeAlreadyUsedException(AppException):
    code = 1010
    message = "Given verification code already used"
    status = 410


class PasswordValidationException(AppException):
    code = 1011
    message = "Password is not valid"
    status = 400


class CurrentPasswordIncorrectException(AppException):
    code = 1012
    message = "The current password is incorrect"
    status = 400


class UserShouldBeStudentException(AppException):
    code = 1013
    message = 'Only students can access this field'
    status = 403


class StudentIsNotInClassException(AppException):
    code = 1014
    message = "Student has not joined the class"
    status = 400


class UserGenderDoesNotMatchWithClassException(AppException):
    code = 1015
    message = "student gender doesn't match with class gender"
    status = 400


class UserIsNotStudentException(AppException):
    code = 1016
    message = "given user isn't registered as student"
    status = 400


class ClassNotFoundException(AppException):
    code = 1017
    message = "Class not found."
    status = 404


class UserNotFoundException(AppException):
    code = 1018
    message = "User not found."
    status = 404


class UpdateClassInfoDeniedPermission(AppException):
    code = 1019
    message = "Can't update class basic information when there are some students inside it."
    status = 403


class BacktoryException(AppException):
    code = 1020
    message = "Backtory exception"
    status = 400


class NullFilesRequestException(AppException):
    code = 1021
    message = "Null request for upload"
    status = 400


class MemberNotFoundException(AppException):
    code = 1022
    message = "Given user is not a member of requested group"
    status = 404


class FileNotFoundException(AppException):
    code = 1023
    message = "File not found."
    status = 404


class BadgeDoesNotMatchWithClassException(AppException):
    code = 1024
    message = "Given badge does not match with this class."
    status = 404


class BadgeDoesNotMatchWithGroupException(AppException):
    code = 1025
    message = "Given badge does not match with this group(badge should match with group's class)."
    status = 400


class UserNotInConversationException(AppException):
    code = 1026
    message = "Given user is not joined in this conversation."
    status = 403


class ConnectionErrorException(AppException):
    code = 1027
    message = "Remote end closed connection without response"
    status = 503
