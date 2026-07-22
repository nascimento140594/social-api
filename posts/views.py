import django_filters
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from interactions.models import Follow, Like

from .models import Post
from .permissions import IsPostAuthorOrReadOnly
from .serializers import PostSerializer


class PostFilter(django_filters.FilterSet):
    """
    Filters posts by author id without validating that the
    author actually exists, so an unknown id simply returns
    an empty queryset instead of a 400 error.
    """

    author = django_filters.NumberFilter(
        field_name="author_id",
    )

    class Meta:
        model = Post
        fields = [
            "author",
        ]


@extend_schema(tags=["Posts"])
class PostViewSet(viewsets.ModelViewSet):
    queryset = (
        Post.objects
        .select_related("author")
        .all()
    )

    serializer_class = PostSerializer

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_class = PostFilter

    search_fields = [
        "content",
        "author__username",
    ]

    ordering_fields = [
        "created_at",
    ]

    ordering = [
        "-created_at",
    ]

    def get_permissions(self):
        """
        Any authenticated user can list, retrieve, create,
        like and unlike posts.

        Only the post author can update or delete a post.
        """
        if self.action in [
            "update",
            "partial_update",
            "destroy",
        ]:
            permission_classes = [
                permissions.IsAuthenticated,
                IsPostAuthorOrReadOnly,
            ]
        else:
            permission_classes = [
                permissions.IsAuthenticated,
            ]

        return [
            permission()
            for permission in permission_classes
        ]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @extend_schema(
        summary="Like a post",
        description="Authenticated user likes a post.",
    )
    @action(
        detail=True,
        methods=["post"],
    )
    def like(self, request, pk=None):
        post = self.get_object()

        like, created = Like.objects.get_or_create(
            user=request.user,
            post=post,
        )

        if not created:
            return Response(
                {
                    "detail": "You already liked this post."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "detail": "Post liked successfully."
            },
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        summary="Unlike a post",
        description="Remove like from a post.",
    )
    @action(
        detail=True,
        methods=["delete"],
    )
    def unlike(self, request, pk=None):
        post = self.get_object()

        deleted, _ = Like.objects.filter(
            user=request.user,
            post=post,
        ).delete()

        if deleted == 0:
            return Response(
                {
                    "detail": "Like not found."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            status=status.HTTP_204_NO_CONTENT,
        )

    @extend_schema(
        summary="User feed",
        description="Posts from followed users.",
    )
    @action(
        detail=False,
        methods=["get"],
    )
    def feed(self, request):
        following_ids = Follow.objects.filter(
            follower=request.user
        ).values_list(
            "following",
            flat=True,
        )

        queryset = (
            Post.objects
            .select_related("author")
            .filter(
                author__in=following_ids
            )
            .order_by("-created_at")
        )

        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(
                page,
                many=True,
            )
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)
