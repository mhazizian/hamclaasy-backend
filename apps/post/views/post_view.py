from rest_framework import generics, status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from apps.post.models import Post, MAX_LIKE_COUNT_FOR_USER
from apps.user.permissions import SeePostPermission, TeacherOrParentPermission
from ..serializers import AddEmojiSerializer, LikePostSerializer


class SeePost(GenericAPIView):
    """
    See a post, in response:
    if is_teacher return seen_count
    if is_parent return HTTP_204_NO_CONTENT
    """
    permission_classes = (TeacherOrParentPermission, SeePostPermission,)
    # permission_classes = (TeacherPermission, SeePostPermission,)

    queryset = Post.objects.all()

    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'

    def get(self, request, *args, **kwargs):
        post = self.get_object()
        post.see(request.user)

        return Response({'seen_count': post.seen_count}, status=status.HTTP_200_OK)
        # return Response(status=status.HTTP_204_NO_CONTENT)


class AddEmojiPost(generics.CreateAPIView):
    """
    add emoji
    """
    permission_classes = (SeePostPermission,)
    # permission_classes = (ParentPostPermission,)

    queryset = Post.objects.all()
    serializer_class = AddEmojiSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            post = self.get_object()
            post.update_emoji(self.request.user, serializer['emoji'].value)

            return Response(
                post.emoji_count,
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LikePost(generics.CreateAPIView):
    """
    add emoji
    """
    permission_classes = (SeePostPermission,)
    # permission_classes = (ParentPostPermission,)

    queryset = Post.objects.all()
    serializer_class = LikePostSerializer
    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post = self.get_object()
        count = post.inc_like(self.request.user, serializer['count'].value)

        return Response(
            {
                "count": count,
                "is_max": count == MAX_LIKE_COUNT_FOR_USER
            },
            status=status.HTTP_204_NO_CONTENT
        )
