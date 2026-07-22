from django.contrib import admin

from .models import Comment, Follow, Like


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "follower",
        "following",
        "created_at",
    )

    search_fields = (
        "follower__username",
        "following__username",
    )

    list_filter = (
        "created_at",
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "author",
        "post",
        "created_at",
    )

    search_fields = (
        "author__username",
        "content",
    )

    list_filter = (
        "created_at",
    )


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "post",
        "created_at",
    )

    search_fields = (
        "user__username",
    )

    list_filter = (
        "created_at",
    )
