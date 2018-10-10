import html
import json
import random
import subprocess
import re

from uuid import uuid4
from os import mkdir
from os.path import splitext, basename, join

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.crypto import get_random_string as _get_random_string

from apps.file.models import File
from utils import exc
from utils.optimizer import image_optimizer


def represents_int(s):
    try:
        int(s)
        return True
    except ValueError:
        return False


def get_random_5_digit():
    random_number = random.randint(10000, 99999)
    return random_number


def get_random_32_digit_string():
    random_string = _get_random_string(
        length=32,
        allowed_chars='abcdefghijklmnopqrstuvwxyz0123456789',
    )
    return random_string


def gen_random_string(length=5):
    return _get_random_string(
        length=length,
        allowed_chars='123456789QWERTYUPASDFGHJKLZXCVBNM',
    )


def gen_random_digit(length=5):
    return _get_random_string(
        length=length,
        allowed_chars='123456789',
    )


def get_md5sum(directory_name):
    command = 'md5sum "{}"'.format(directory_name)
    process = subprocess.Popen(command,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT,
                               shell=True)
    raw_result = process.communicate()
    return raw_result[0].decode('utf8').split(' ')[0]


def get_filesize(filepath):
    command = 'wc -c <  "{}"'.format(filepath)
    process = subprocess.Popen(command,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT,
                               shell=True)
    raw_result = process.communicate()
    return int(raw_result[0].decode('utf-8'))


def get_meta_info(filename):
    cmd_get_meta = 'exiftool -j "{filename}"'.format(filename=filename)
    process = subprocess.Popen(cmd_get_meta,
                               stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT,
                               shell=True)
    raw_result = process.communicate()
    meta = json.loads(str(raw_result[0], 'utf-8'))[0]

    pop_keys = ['SourceFile', 'FileName', 'Directory', 'FilePermissions',
                'FileModifyDate', 'FileAccessDate', 'FileInodeChangeDate',
                'ExifToolVersion', 'Directory', 'Error', 'UserComment']
    for key in pop_keys:
        if key in meta.keys():
            meta.pop(key)

    return meta


def save_file_to_media(input_file, user, is_public=False, klass=None):
    from apps.file.models import File

    fs = FileSystemStorage()

    file_uuid = str(uuid4())
    directory_name = join(settings.MEDIA_ROOT, file_uuid)
    mkdir(directory_name)

    filepath = join(directory_name, input_file.name)
    fs.save(filepath, input_file)
    file_obj = File(
        orig_name=input_file.name,
        uuid=file_uuid,
        md5sum=get_md5sum(filepath),
        filesize=get_filesize(filepath),
        meta=get_meta_info(filepath),
        creator=user
    )
    if is_public:
        file_obj.is_public = True
    else:
        file_obj.klass = klass

    file_obj.save()
    return file_obj


def save_public_file_to_media(request):
    from apps.file.models import File
    fs = FileSystemStorage()

    input_file = request.FILES['inputFile']

    file_uuid = str(uuid4())

    orig_filename, file_ext = splitext(basename(input_file.name))
    directory_name = join(settings.MEDIA_ROOT, file_uuid)
    filename = file_uuid + file_ext

    filepath = join(directory_name, filename)
    fs.save(filepath, input_file)

    file_obj = File(
        orig_name=filename,
        uuid=file_uuid,
        md5sum=get_md5sum(filepath),
        filesize=get_filesize(filepath),
        meta=get_meta_info(filepath),
        is_public=True,
        is_optimized=False,
        creator=request.user
    )

    file_obj.save()
    return file_obj


def save_files_to_media(request, is_public=False, klass=None, conversation=None):
    from apps.file.models import File
    fs = FileSystemStorage()

    file_items = {}
    for data_item in request.data:
        file_match = re.search('^fileToUpload\[(\d+)\]$', data_item)
        if file_match and file_match.groups():
            item_index = file_match.groups()[0]

            if item_index not in file_items:
                file_items[item_index] = {}

            file_items[item_index]['file_to_upload'] = request.data[data_item]
        else:
            optimize_match = re.search('^optimizeType\[(\d+)\]$', data_item)
            if optimize_match and optimize_match.groups():
                item_index = optimize_match.groups()[0]

                if item_index not in file_items:
                    file_items[item_index] = {}

                file_items[item_index]['optimize_type'] = request.data[data_item]

    files = []
    for file_item_key in file_items:
        input_file = file_items[file_item_key]['file_to_upload']
        # TODO: checking validation. if input_file.name is not exist

        optimize_type = file_items[file_item_key].get('optimize_type')

        file_uuid = str(uuid4())
        if is_public:
            orig_filename, file_ext = splitext(basename(input_file.name))
            directory_name = join(settings.MEDIA_ROOT, file_uuid)
            filename = file_uuid + file_ext
        else:
            directory_name = join(settings.MEDIA_ROOT, file_uuid)
            mkdir(directory_name)
            filename = input_file.name

        filepath = join(directory_name, filename)
        fs.save(filepath, input_file)

        is_optimized = False
        if optimize_type == 'image':
            is_success, filepath = image_optimizer(filepath)
            filename = basename(filepath)
            is_optimized = is_success

        file_obj = File(
            orig_name=filename,
            uuid=file_uuid,
            md5sum=get_md5sum(filepath),
            filesize=get_filesize(filepath),
            meta=get_meta_info(filepath),
            is_optimized=is_optimized,
            creator=request.user
        )
        if is_public:
            file_obj.is_public = True
        else:
            file_obj.klass = klass
            file_obj.conversation = conversation

        file_obj.save()
        files.append(file_obj)
    return files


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


def dict_fetchall(cursor):
    """
    Returns all rows from a cursor as a dict
    """
    desc = cursor.description
    return [
        dict(zip([col[0] for col in desc], row))
        for row in cursor.fetchall()
    ]


def convert_to_file_object(files_uuid):
    files = []
    for file_uuid in files_uuid:
        try:
            file = File.objects.get(uuid=file_uuid)
        except File.DoesNotExist:
            raise exc.FileNotFoundException

        files.append(file)
    return files


def clean_html_tags(raw_html, add_enter_instead_br=True):
    if add_enter_instead_br:
        raw_html = raw_html.replace('<br />', '\n')
        raw_html = raw_html.replace('<br/>', '\n')
        raw_html = raw_html.replace('<br>', '\n')
        raw_html = raw_html.replace('</p>', '\n')

    cleaner = re.compile('<.*?>')
    clean_text = re.sub(cleaner, '', raw_html)

    return html.unescape(clean_text)


def fix_extra_enter_ckeditor(data):
    temp = data.replace('\n', '')
    return temp.replace('\r', '')


def normalize_mobile(mobile):
    """
    Normalize the mobile number.
    """
    if not represents_int(mobile):
        raise exc.MobileInvalidException

    if len(mobile) == 11 and mobile[0] == '0':
        mobile = '98' + mobile[1:]
    if len(mobile) == 10 and mobile[0] == '9':
        mobile = '98' + mobile[:]
    if len(mobile) != 12 or (not mobile[:2] == '98'):
        raise exc.MobileInvalidException
    return mobile


def replace_persian_digit(number):
    temp = number.replace('۱', '1')
    temp = temp.replace('١', '1')
    temp = temp.replace('۲', '2')
    temp = temp.replace('٢', '2')
    temp = temp.replace('۳', '3')
    temp = temp.replace('٣', '3')
    temp = temp.replace('۴', '4')
    # temp = temp.replace('۴', '4')
    temp = temp.replace('۵', '5')
    # temp = temp.replace('۵', '5')
    temp = temp.replace('۶', '6')
    # temp = temp.replace('۶', '6')
    temp = temp.replace('۷', '7')
    temp = temp.replace('٧', '7')
    temp = temp.replace('۸', '8')
    temp = temp.replace('٨', '8')
    temp = temp.replace('۹', '9')
    temp = temp.replace('٩', '9')
    temp = temp.replace('۰', '0')
    temp = temp.replace('٠', '0')

    return temp
