from os.path import join
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from utils import exc
from utils.backtory import FileItem, upload_files
from utils.common import save_file_to_media


class FileView(APIView):
    def post(self, request, format=None):
        if not request.FILES:
            raise exc.NullFilesRequestException

        file_tuples = []
        for request_file in request.FILES:
            file_obj = save_file_to_media(
                request.FILES[request_file], request.user
            )
            file_tuples.append(
                (FileItem(join(file_obj.uuid, file_obj.orig_name), file_obj.uuid),
                 file_obj)
            )

        backtory_response = upload_files(file_tuples)

        for index, file_tuple in enumerate(file_tuples):
            file_obj = file_tuple[1]
            file_obj.link = backtory_response[index]
            file_obj.save()

        response = {
            'saved_files_urls': backtory_response
        }
        return Response(data=response, status=status.HTTP_200_OK)
