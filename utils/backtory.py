import requests
from os.path import join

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

    response = requests.api.request(
        http_method,
        settings.BACKTORY_API_SERVICE_PREFIX + url,
        **kwargs
    )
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
    storage_header = {
        'X-Backtory-Storage-Id': settings.BACKTORY_STORAGE_ID,
        'Authorization': 'Bearer ' + GlobalConfig().backtory_master_access_token
    }
    if 'headers' in kwargs:
        kwargs['headers'].update(storage_header)
    else:
        kwargs['headers'] = storage_header

    response = requests.api.request(
        http_method,
        settings.BACKTORY_STORAGE_SERVICE_PREFIX + url,
        **kwargs
    )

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

    raise exc.BacktoryException(message=response.json(), status=status_code)


def create_directory(path):
    return storage_request(
        'post', '/directories',
        json={
            'path': path
        }
    )


class FileItem:
    file_to_upload = ''
    path = '/'
    replacing = False

    def __init__(self, file_to_upload, path='/', replacing=True):
        self.file_to_upload = file_to_upload
        self.path = path
        self.replacing = replacing


def upload_files(file_tuples):
    """
    :param file_tuples: [ (file_item, file_obj), (...), ... ]
    """
    multiple_files = []
    data = []
    for idx, file_tuple in enumerate(file_tuples):
        file_item = file_tuple[0]
        multiple_files.append(
            ('fileItems[' + str(idx) + '].fileToUpload',
             open(join(settings.MEDIA_ROOT, file_item.file_to_upload), 'rb'))
        )
        data.append(
            ('fileItems[' + str(idx) + '].path', file_item.path)
        )
        data.append(
            ('fileItems[' + str(idx) + '].replacing', file_item.replacing)
        )

    backtory_response = storage_request(
        'post', '/files',
        files=multiple_files,
        data=data
    )

    response = []
    for item in backtory_response.json()['savedFilesUrls']:
        response.append('{}{}'.format(
            settings.BACKTORY_STORAGE_SERVE_PREFIX, item
        ))
    return response
