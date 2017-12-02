from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

from utils.api_exceptions import ApiException
from utils.app_exceptions import AppException


class ExceptionMiddleware(MiddlewareMixin):
    def process_exception(self, request, exception):
        def api_exception_handler():
            return JsonResponse(
                dict(
                    type=type(exception).__name__,
                    code=exception.code,
                    message=exception.message
                ),
                status=exception.status
            )

        def app_exception_handler():
            pass

        exception_handler = {
            ApiException: api_exception_handler,
            AppException: app_exception_handler,
        }

        result = exception_handler.get(exception.__class__.__base__)
        return result() if result else None
