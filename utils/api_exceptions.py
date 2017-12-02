class ApiException(Exception):
    pass


class UserNotExistException(ApiException):
    code = 1001
    message = 'User does not exist'
    status = 404

