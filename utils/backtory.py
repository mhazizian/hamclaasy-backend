import requests
import json
from os.path import join, splitext, basename

from hamclassy import settings
from utils import exc
from utils.common import GlobalConfig


def api_request(http_method, url, **kwargs):
    api_header = {
        'X-Backtory-Authentication-Id': settings.BACKTORY_AUTHENTICATION_ID
    }
    if 'headers' in kwargs:
        kwargs['headers'].update(api_header)
    else:
        kwargs['headers'] = api_header

    try:
        response = requests.api.request(
            http_method,
            settings.BACKTORY_API_SERVICE_PREFIX + url,
            **kwargs
        )
    except requests.exceptions.ConnectionError:
        raise exc.ConnectionErrorException

    if 200 <= response.status_code <= 299:
        return response
    raise exc.BacktoryException(message=response.json(), status=response.status_code)


def master_login():
    return api_request(
        'post', '/auth/login',
        headers={
            'X-Backtory-Authentication-Key': settings.BACKTORY_AUTHENTICATION_MASTER_KEY
        }
    )


def storage_request(http_method, url, **kwargs):
    if not kwargs['files']:
        raise exc.NullFilesRequestException

    storage_header = {
        'X-Backtory-Storage-Id': settings.BACKTORY_STORAGE_ID,
        'Authorization': 'Bearer ' + GlobalConfig().backtory_master_access_token
    }
    if 'headers' in kwargs:
        kwargs['headers'].update(storage_header)
    else:
        kwargs['headers'] = storage_header

    try:
        response = requests.api.request(
            http_method,
            settings.BACKTORY_STORAGE_SERVICE_PREFIX + url,
            **kwargs
        )
    except requests.exceptions.ConnectionError:
        raise exc.ConnectionErrorException

    status_code = response.status_code
    if 200 <= status_code <= 299:
        return response

    if status_code == 401:
        master_login_response = master_login()
        master_access_token = master_login_response.json()['access_token']
        GlobalConfig.instance.backtory_master_access_token = master_access_token

        print('**************** Get New Access Token ****************')
        print(master_access_token)
        print('******************************************************')

        return storage_request(http_method, url, **kwargs)

    try:
        raise exc.BacktoryException(message=response.json(), status=status_code)
    except json.decoder.JSONDecodeError:
        raise exc.BacktoryException(status=status_code)


def create_directory(path):
    return storage_request(
        'post', '/directories',
        json={
            'path': path
        }
    )


def upload_files(file_objs, is_public=False, klass=None, conversation=None):
    """
    Upload multiple files to backtory storage
    :param file_objs: List of File objects
    :param is_public: File objects is public
    :param klass: klass of File objects
    :param conversation: conversation of File objects
    """
    multiple_files = []
    data = []
    for idx, file_obj in enumerate(file_objs):
        multiple_files.append(
            ('fileItems[' + str(idx) + '].fileToUpload',
             open(join(settings.MEDIA_ROOT, file_obj.uuid, file_obj.orig_name), 'rb'))
        )
        if file_obj.is_public:
            file_path = 'public'
        elif file_obj.is_optimized:

            if file_obj.klass:
                file_path = 'class/{}'.format(str(file_obj.klass_id))
            if file_obj.conversation:
                file_path = 'conversation/{}'.format(str(file_obj.conversation_id))

        else:
            if file_obj.klass:
                file_path = 'class/{}/{}'.format(str(file_obj.klass_id), file_obj.uuid)
            if file_obj.conversation:
                file_path = 'conversation/{}/{}'.format(str(file_obj.conversation_id), file_obj.uuid)

        data.append(
            ('fileItems[' + str(idx) + '].path', file_path)
        )
        data.append(
            ('fileItems[' + str(idx) + '].replacing', 'false')
        )

    backtory_response = storage_request(
        'post', '/files',
        files=multiple_files,
        data=data
    )

    saved_files_urls = backtory_response.json()['savedFilesUrls']
    saved_files_uuid = []
    for index, file_obj in enumerate(file_objs):
        backtory_response_split = saved_files_urls[index].split("/")

        if is_public:
            public_path = backtory_response_split[1]
            real_filename = backtory_response_split[2]
            link = "{}/{}/{}".format(
                settings.BACKTORY_STORAGE_SERVE_PREFIX,
                public_path,
                real_filename
            )
        elif file_obj.is_optimized:
            if file_obj.klass:
                class_id = backtory_response_split[2]
                real_filename = backtory_response_split[3]
                link = "{}/class/{}/{}".format(
                    settings.BACKTORY_STORAGE_SERVE_PREFIX,
                    class_id,
                    real_filename
                )
            if file_obj.conversation:
                conversation_id = backtory_response_split[2]
                real_filename = backtory_response_split[3]
                link = "{}/conversation/{}/{}".format(
                    settings.BACKTORY_STORAGE_SERVE_PREFIX,
                    conversation_id,
                    real_filename
                )
        else:
            if file_obj.klass:
                file_uuid = backtory_response_split[3]
                real_filename = backtory_response_split[4]
                link = "{}/class/{}/{}/{}".format(
                    settings.BACKTORY_STORAGE_SERVE_PREFIX,
                    klass.id,
                    file_uuid,
                    real_filename
                )
            if file_obj.conversation:
                file_uuid = backtory_response_split[3]
                real_filename = backtory_response_split[4]
                link = "{}/conversation/{}/{}/{}".format(
                    settings.BACKTORY_STORAGE_SERVE_PREFIX,
                    conversation.id,
                    file_uuid,
                    real_filename
                )

        file_obj.link = link
        file_obj.save()

        saved_files_uuid.append(file_obj.uuid)

    response = {
        'saved_files_uuid': saved_files_uuid
    }
    return response
