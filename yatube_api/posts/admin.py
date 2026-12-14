"""Admin site settings for posts, comments, groups and follows."""
from django.contrib import admin

from .models import Comment, Follow, Group, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "text", "author", "group", "pub_date")
    list_filter = ("group", "pub_date")
    search_fields = ("text", "author__username")
    list_select_related = ("author", "group")


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "slug")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "text", "author", "post", "created")
    search_fields = ("text", "author__username")
    list_select_related = ("author", "post")


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "following")
    search_fields = ("user__username", "following__username")
    list_select_related = ("user", "following")
