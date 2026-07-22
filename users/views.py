from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema

from rest_framework import (
    filters,
    generics,
    permissions,
    status,
    viewsets,
)
from rest_framework.decorators import action
from rest_framework.response import Response

from interactions.models import Follow

from .models import Profile
from .permissions import IsProfileOwnerOrReadOnly
from .serializers import (
    ProfileSerializer,
    RegisterSerializer,
    UserSerializer,
)


class RegisterAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [
        permissions.AllowAny,
    ]


@extend_schema(tags=["Users"])
class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()

    serializer_class = UserSerializer

    permission_classes = [
        permissions.IsAuthenticated,
    ]

    filter_backends = [
        filters.SearchFilter,
        DjangoFilterBackend,
    ]

    search_fields = (
        "username",
        "email",
    )

    @action(
        detail=True,
        methods=["post"],
    )
    def follow(self, request, pk=None):
        user_to_follow = get_object_or_404(
            User,
            pk=pk,
        )

        if request.user == user_to_follow:
            return Response(
                {
                    "detail":
                    "You cannot follow yourself."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        _, created = Follow.objects.get_or_create(
            follower=request.user,
            following=user_to_follow,
        )

        if not created:
            return Response(
                {
                    "detail":
                    "You already follow this user."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "detail":
                "User followed successfully."
            },
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=True,
        methods=["delete"],
    )
    def unfollow(self, request, pk=None):
        user_to_unfollow = get_object_or_404(
            User,
            pk=pk,
        )

        deleted, _ = Follow.objects.filter(
            follower=request.user,
            following=user_to_unfollow,
        ).delete()

        if deleted == 0:
            return Response(
                {
                    "detail":
                    "You are not following this user."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "detail":
                "User unfollowed successfully."
            },
            status=status.HTTP_204_NO_CONTENT,
        )


@extend_schema(tags=["Profiles"])
class ProfileViewSet(viewsets.ModelViewSet):
    queryset = (
        Profile.objects
        .select_related("user")
    )

    serializer_class = ProfileSerializer

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
        DjangoFilterBackend,
    ]

    search_fields = (
        "user__username",
        "location",
    )

    ordering_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    def get_permissions(self):
        if self.action in [
            "list",
            "retrieve",
        ]:
            permission_classes = [
                permissions.AllowAny,
            ]
        else:
            permission_classes = [
                permissions.IsAuthenticated,
                IsProfileOwnerOrReadOnly,
            ]

        return [
            permission()
            for permission in permission_classes
        ]

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user,
        )
