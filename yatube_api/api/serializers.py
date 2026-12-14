"""Serializers for the Yatube API."""
from django.contrib.auth import get_user_model
from rest_framework import serializers

from posts.models import Comment, Follow, Group, Post

User = get_user_model()


class PostSerializer(serializers.ModelSerializer):
    """Post; the author is set from the request user."""

    author = serializers.SlugRelatedField(
        slug_field="username", read_only=True
    )

    class Meta:
        fields = ("id", "text", "author", "image", "pub_date", "group")
        model = Post


class CommentSerializer(serializers.ModelSerializer):
    """Comment; the author and the post are set by the view."""

    author = serializers.SlugRelatedField(
        read_only=True, slug_field="username"
    )

    class Meta:
        fields = ("id", "author", "post", "text", "created")
        read_only_fields = ("author", "post", "created")
        model = Comment


class GroupSerializer(serializers.ModelSerializer):
    """Group (community) that posts can belong to."""

    class Meta:
        model = Group
        fields = ("id", "title", "slug", "description")


class FollowSerializer(serializers.ModelSerializer):
    """Follow another user by username."""

    user = serializers.SlugRelatedField(read_only=True, slug_field="username")
    following = serializers.SlugRelatedField(
        slug_field="username", queryset=User.objects.all()
    )

    def validate(self, attrs):
        """Forbid following yourself and following the same user twice."""
        request_user = self.context["request"].user
        following_user = attrs["following"]
        if request_user == following_user:
            raise serializers.ValidationError(
                {"following": "You cannot follow yourself."}
            )
        if Follow.objects.filter(
            user=request_user,
            following=following_user
        ).exists():
            raise serializers.ValidationError(
                {"following": "You already follow this user."}
            )
        return attrs

    class Meta:
        model = Follow
        fields = ("user", "following")
