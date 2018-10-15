from rest_framework.pagination import LimitOffsetPagination


class LimitOffsetWithLargerPagePagination(LimitOffsetPagination):
    default_limit = 60
