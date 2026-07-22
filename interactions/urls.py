from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CommentViewSet,
    FollowViewSet,
    LikeViewSet,
)

router = DefaultRouter()
router.register(r"follows", FollowViewSet, basename="follow")
router.register(r"comments", CommentViewSet, basename="comment")
router.register(r"likes", LikeViewSet, basename="like")

urlpatterns = [
    path("", include(router.urls)),
]
