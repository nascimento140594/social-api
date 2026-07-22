from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProfileViewSet, RegisterAPIView, UserViewSet

router = DefaultRouter()
router.register(r"profiles", ProfileViewSet, basename="profile")
router.register(r"", UserViewSet, basename="user")

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("", include(router.urls)),
]
