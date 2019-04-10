from rest_framework import generics, status, exceptions
from rest_framework.generics import GenericAPIView, get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.post.models import Post, MAX_LIKE_COUNT_FOR_USER, PostUserActivity
from apps.post.tasks import see_posts
from apps.user.permissions import SeePostPermission, TeacherOrParentOrManagerPermission
from ..serializers import AddEmojiSerializer, LikePostSerializer, SeePostSerializer


class SeePost(GenericAPIView):
    """
    See a post, in response:
    if is_teacher return seen_count
    if is_parent return HTTP_204_NO_CONTENT
    """
    # TODO: delete this endpoint
    permission_classes = (TeacherOrParentOrManagerPermission, SeePostPermission,)
    # permission_classes = (TeacherPermission, SeePostPermission,)

    queryset = Post.objects.all()
    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'

    def get(self, request, *args, **kwargs):
        post = self.get_object()
        post.see(request.user)

        return Response({'seen_count': post.seen_count}, status=status.HTTP_200_OK)
        # return Response(status=status.HTTP_204_NO_CONTENT)


class SeePostView(GenericAPIView):
    permission_classes = (TeacherOrParentOrManagerPermission,)
    serializer_class = SeePostSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)

        post_ids = serializer.validated_data['post_ids']
        see_posts.delay(post_ids, request.user.id)

        return Response(status=status.HTTP_204_NO_CONTENT)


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


class LikePost(generics.ListCreateAPIView):
    """
    add emoji
    """
    permission_classes = (IsAuthenticated, SeePostPermission,)
    serializer_class = LikePostSerializer

    lookup_field = 'id'
    lookup_url_kwarg = 'post_id'

    def get_object(self):
        post = get_object_or_404(
            Post.objects.all(),
            id=self.kwargs[self.lookup_url_kwarg],
        )

        if not SeePostPermission.has_perm(post, self.request.user):
            raise exceptions.PermissionDenied()

        return post

    def get_queryset(self):
        return PostUserActivity.objects.filter(post=self.get_object())

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post = self.get_object()
        count = post.inc_like(self.request.user, serializer.validated_data['count'])

        return Response(
            {
                "count": count,
                "is_max": count == MAX_LIKE_COUNT_FOR_USER
            },
            status=status.HTTP_200_OK
        )
