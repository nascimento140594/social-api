from rest_framework.permissions import (
    SAFE_METHODS,
    BasePermission,
)


class IsPostAuthorOrReadOnly(BasePermission):
    """
    Only the author can edit or delete the post.
    Everyone can read.
    """

    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):
        if request.method in SAFE_METHODS:
            return True

        return obj.author == request.user
