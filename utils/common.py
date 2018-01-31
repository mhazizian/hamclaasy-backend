import json
import random
import subprocess
import re

from uuid import uuid4
from os import mkdir
from os.path import splitext, basename, join

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.crypto import get_random_string

from apps.file.models import File
from utils import exc
from utils.optimizer import image_optimizer


def get_random_5_digit():
    random_number = random.randint(10000, 99999)
    return random_number


def get_random_32_digit_string():
    random_string = get_random_string(
        length=32, allowed_chars='abcdefghijklmnopqrstuvwxyz0123456789')
    return random_string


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
                'ExifToolVersion', 'Directory', 'Error']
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


def save_files_to_media(request, is_public=False, klass=None):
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

        file_obj.save()
        files.append(file_obj)
    return files


def save_files_to_media2(request, is_public=False, klass=None):
    from apps.file.models import File
    fs = FileSystemStorage()

    file_items = {}
    for data_item in request.data:
        file_match = re.search('^fileToUpload_(\d+)$', data_item)
        if file_match and file_match.groups():
            item_index = file_match.groups()[0]

            if item_index not in file_items:
                file_items[item_index] = {}

            file_items[item_index]['file_to_upload'] = request.data[data_item]
        else:
            optimize_match = re.search('^optimizeType_(\d+)$', data_item)
            if optimize_match and optimize_match.groups():
                item_index = optimize_match.groups()[0]

                if item_index not in file_items:
                    file_items[item_index] = {}

                file_items[item_index]['optimize_type'] = request.data[data_item]

    files = []
    for file_item_key in file_items:
        input_file = file_items[file_item_key]['file_to_upload']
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
