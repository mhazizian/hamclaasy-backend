from .settings import *

DEBUG = True
INTERNAL_IPS = [
    'localhost',
    '127.0.0.1',
    '192.168.88.248'
]
ALLOWED_HOSTS += INTERNAL_IPS
