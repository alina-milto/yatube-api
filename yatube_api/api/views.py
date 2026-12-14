"""API views for posts, comments, groups and follows."""
from django.shortcuts import get_object_or_404
from rest_framework import filters, mixins, viewsets
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import (
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)

from posts.models import Group, Post
from .permissions import IsAuthorOrReadOnly
from .serializers import (
    CommentSerializer,
    FollowSerializer,
    GroupSerializer,
    PostSerializer,
)


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only list of groups; groups are created in the admin."""

    queryset = Group.objects.all()
    serializer_class = GroupSerializer


class PostViewSet(viewsets.ModelViewSet):
    """CRUD for posts; only the author can change or delete a post."""

    queryset = Post.objects.select_related("author")
    serializer_class = PostSerializer
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)
    pagination_class = LimitOffsetPagination

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    """CRUD for comments of one post."""

    serializer_class = CommentSerializer
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)

    def get_post(self):
        """Return the post from the URL or raise 404."""
        return get_object_or_404(Post, id=self.kwargs["post_pk"])

    def get_queryset(self):
        return self.get_post().comments.select_related("author")

    def perform_create(self, serializer):
        post = self.get_post()
        serializer.save(author=self.request.user, post=post)


class FollowViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """List and create follows of the current user."""

    serializer_class = FollowSerializer
    permission_classes = (IsAuthenticated,)
    search_fields = ("following__username",)
    filter_backends = (filters.SearchFilter,)

    def get_queryset(self):
        return self.request.user.follows.select_related("user", "following")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
