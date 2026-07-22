from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Comment, Follow, Like


class FollowSerializer(serializers.ModelSerializer):
    follower = serializers.StringRelatedField(
        read_only=True
    )

    following = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all()
    )

    class Meta:
        model = Follow

        fields = (
            "id",
            "follower",
            "following",
            "created_at",
        )

        read_only_fields = (
            "id",
            "follower",
            "created_at",
        )

    def validate_following(self, value):
        request = self.context.get("request")

        if request.user == value:
            raise serializers.ValidationError(
                "You cannot follow yourself."
            )

        return value


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(
        read_only=True
    )

    class Meta:
        model = Comment

        fields = (
            "id",
            "author",
            "post",
            "content",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "author",
            "created_at",
            "updated_at",
        )

    def validate_content(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Comment cannot be empty."
            )

        return value


class LikeSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(
        read_only=True
    )

    class Meta:
        model = Like

        fields = (
            "id",
            "user",
            "post",
            "created_at",
        )

        read_only_fields = (
            "id",
            "user",
            "created_at",
        )
