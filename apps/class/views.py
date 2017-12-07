from django.http import Http404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import ClassSerializer
from apps.user.permissions import TeacherPermission
from .permissions import ClassPermission
from .models import Class


class ClassList(APIView):
    """
    List all of user's classes, or create a new class.
    """
    permission_classes = [TeacherPermission]
    serializer_class = ClassSerializer

    def get(self, request, format=None):
        snippets = request.user.owned_classes.all()
        serializer = ClassSerializer(snippets, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        serializer = ClassSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ClassDetail(APIView):
    """
    Retrieve, update or delete a class instance.
    """
    permission_classes = [TeacherPermission, ClassPermission]
    serializer_class = ClassSerializer

    def get_object(self, pk):
        try:
            obj = Class.objects.get(pk=pk)
        except Class.DoesNotExist:
            raise Http404

        self.check_object_permissions(self.request, obj)
        return obj

    def get(self, request, pk, format=None):
        kelass = self.get_object(pk)
        serializer = ClassSerializer(kelass)
        return Response(serializer.data)

    def put(self, request, pk, format=None):
        snippet = self.get_object(pk)
        serializer = ClassSerializer(snippet, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        snippet = self.get_object(pk)
        snippet.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
