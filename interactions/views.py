from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, permissions, viewsets

from .models import Comment, Follow, Like
from .permissions import (
    IsCommentAuthorOrReadOnly,
    IsFollowOwnerOrReadOnly,
    IsLikeOwnerOrReadOnly,
)
from .serializers import (
    CommentSerializer,
    FollowSerializer,
    LikeSerializer,
)


@extend_schema(tags=["Follows"])
class FollowViewSet(viewsets.ModelViewSet):
    queryset = (
        Follow.objects.select_related(
            "follower",
            "following",
        )
    )

    serializer_class = FollowSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        IsFollowOwnerOrReadOnly,
    ]

    filter_backends = [
        DjangoFilterBackend,
        filters.OrderingFilter,
    ]

    filterset_fields = (
        "follower",
        "following",
    )

    ordering_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    def perform_create(self, serializer):
        serializer.save(follower=self.request.user)


@extend_schema(tags=["Comments"])
class CommentViewSet(viewsets.ModelViewSet):
    queryset = (
        Comment.objects.select_related(
            "author",
            "post",
        )
    )

    serializer_class = CommentSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        IsCommentAuthorOrReadOnly,
    ]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = (
        "content",
    )

    filterset_fields = (
        "post",
        "author",
    )

    ordering_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


@extend_schema(tags=["Likes"])
class LikeViewSet(viewsets.ModelViewSet):
    queryset = (
        Like.objects.select_related(
            "user",
            "post",
        )
    )

    serializer_class = LikeSerializer

    permission_classes = [
        permissions.IsAuthenticated,
        IsLikeOwnerOrReadOnly,
    ]

    filter_backends = [
        DjangoFilterBackend,
        filters.OrderingFilter,
    ]

    filterset_fields = (
        "user",
        "post",
    )

    ordering_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
