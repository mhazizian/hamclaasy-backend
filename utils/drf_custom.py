from django.http import Http404
from django.core.exceptions import PermissionDenied

from rest_framework import exceptions, status
from rest_framework.compat import set_rollback
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    if isinstance(exc, exceptions.APIException):
        headers = {}
        if getattr(exc, 'auth_header', None):
            headers['WWW-Authenticate'] = exc.auth_header
        if getattr(exc, 'wait', None):
            headers['Retry-After'] = '%d' % exc.wait

        data = {'type': type(exc).__name__ + "Exception"}
        exc_types = {
            exceptions.ValidationError: {
                'code': 1001,
                'message': 'اطلاعات وارد شده صحیح نمی باشد'
            },
            exceptions.ParseError: {
                'code': 1002,
                'message': 'امکان بررسی درخواست وجود ندارد'
            },
            exceptions.AuthenticationFailed: {
                'code': 1003,
                'message': 'اطلاعات احراز هویت نامعتبر می باشد'
            },
            exceptions.NotAuthenticated: {
                'code': 1004,
                'message': 'احراز هویت فراهم نشده است'
            },
            exceptions.PermissionDenied: {
                'code': 1005,
                'message': 'شما مجاز به انجام این عمل نیستید'
            },
            exceptions.NotFound: {
                'code': 1006,
                'message': 'یافت نشد'
            },
            exceptions.MethodNotAllowed: {
                'code': 1007,
                'message': 'اجازه اجرای این متد وجود ندارد'
            },
            exceptions.NotAcceptable: {
                'code': 1008,
                'message': 'هدر درخواست قابل قبول نمی باشد'
            },
            exceptions.UnsupportedMediaType: {
                'code': 1009,
                'message': 'نوع مدیای موجود در درخواست پشتیبانی نمی شود'
            },
            exceptions.Throttled: {
                'code': 1010,
                'message': 'لطفا چند ثانیه دیگر تلاش نمایید'
            },
        }
        data.update(exc_types[type(exc)])
        if isinstance(exc.detail, (list, dict)):
            data['errors'] = exc.detail

        set_rollback()
        return Response(data, status=exc.status_code, headers=headers)

    elif isinstance(exc, Http404):
        data = {
            'type': 'NotFoundException',
            'code': 1006,
            'message': 'یافت نشد'
        }

        set_rollback()
        return Response(data, status=status.HTTP_404_NOT_FOUND)

    elif isinstance(exc, PermissionDenied):
        data = {
            'type': 'PermissionDeniedException',
            'code': 1005,
            'message': 'شما مجاز به انجام این عمل نیستید'
        }

        set_rollback()
        return Response(data, status=status.HTTP_403_FORBIDDEN)

    return None
