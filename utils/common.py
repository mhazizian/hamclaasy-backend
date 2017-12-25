import random

from uuid import uuid4
from os.path import splitext, basename

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.crypto import get_random_string


def get_random_5_digit():
    random_number = random.randint(10000, 99999)
    return random_number


def get_random_32_digit_string():
    random_string = get_random_string(
        length=32, allowed_chars='abcdefghijklmnopqrstuvwxyz0123456789')
    return random_string


def save_file_to_media(input_file):
    fs = FileSystemStorage()
    orig_filename, file_ext = splitext(basename(input_file.name))
    filename = fs.save(str(uuid4()) + file_ext, input_file)

    return settings.MEDIA_ROOT + '/' + filename


class GlobalConfig:
    """
    Project global config. implementation by Singletone pattern
    """

    class __GlobalConfig:
        def __init__(self, backtory_master_access_token):
            self.backtory_master_access_token = backtory_master_access_token

        def __str__(self):
            return repr(self) + self.backtory_master_access_token

    instance = None

    def __init__(self):
        if not GlobalConfig.instance:
            master_access_token = settings.BACKTORY_MASTER_ACCESS_TOKEN

            if master_access_token is None:
                from utils.backtory import master_login
                master_login_response = master_login()
                master_access_token = master_login_response.json()['access_token']

            GlobalConfig.instance = GlobalConfig.__GlobalConfig(
                master_access_token
            )

    def __getattr__(self, name):
        return getattr(self.instance, name)
