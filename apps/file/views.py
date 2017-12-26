from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from hamclassy import settings
from utils import exc
from utils.backtory import upload_files
from utils.common import save_file_to_media


class FileView(APIView):
    def post(self, request, format=None):
        if not request.FILES:
            raise exc.NullFilesRequestException

        files = []
        for request_file in request.FILES:
            file_obj = save_file_to_media(
                request.FILES[request_file], request.user)
            files.append(file_obj)

        backtory_response = upload_files(files)
        saved_files_uuid = []
        for index, file_obj in enumerate(files):
            backtory_response_split = backtory_response[index].split("/")
            file_uuid = backtory_response_split[1]
            real_filename = backtory_response_split[2]

            file_obj.link = "{}/{}/{}".format(
                settings.BACKTORY_STORAGE_SERVE_PREFIX,
                file_uuid,
                real_filename
            )
            file_obj.save()

            saved_files_uuid.append(file_uuid)

        response = {
            'saved_files_uuid': saved_files_uuid
        }
        return Response(data=response, status=status.HTTP_200_OK)
