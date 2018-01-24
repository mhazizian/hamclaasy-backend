from .settings import *

DEBUG = True
INTERNAL_IPS = [
    'localhost',
    '127.0.0.1',
    '192.168.88.248'
]
ALLOWED_HOSTS += INTERNAL_IPS

INSTALLED_APPS += ['corsheaders']
MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware'] + MIDDLEWARE
CORS_ORIGIN_ALLOW_ALL = True
CORS_ALLOW_CREDENTIALS = True
