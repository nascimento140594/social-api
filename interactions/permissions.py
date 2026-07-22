from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCommentAuthorOrReadOnly(BasePermission):

    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):
        if request.method in SAFE_METHODS:
            return True

        return obj.author == request.user


class IsLikeOwnerOrReadOnly(BasePermission):

    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):
        if request.method in SAFE_METHODS:
            return True

        return obj.user == request.user


class IsFollowOwnerOrReadOnly(BasePermission):

    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):
        if request.method in SAFE_METHODS:
            return True

        return obj.follower == request.user
