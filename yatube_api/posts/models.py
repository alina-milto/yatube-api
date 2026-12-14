"""Database models of Yatube."""
from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

STR_LENGTH = 30


class Group(models.Model):
    """A community that posts can belong to."""

    title = models.CharField("title", max_length=200)
    slug = models.SlugField("slug", unique=True)
    description = models.TextField("description")

    class Meta:
        ordering = ("title",)

    def __str__(self):
        return self.title


class Post(models.Model):
    """A user's post with optional image and group."""

    text = models.TextField("text")
    pub_date = models.DateTimeField("publication date", auto_now_add=True)
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="posts"
    )
    image = models.ImageField(
        "image", upload_to="posts/", null=True, blank=True
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        related_name="posts",
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ("-pub_date", "-id")

    def __str__(self):
        return self.text[:STR_LENGTH]


class Comment(models.Model):
    """A comment to a post."""

    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="comments"
    )
    post = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name="comments"
    )
    text = models.TextField("text")
    created = models.DateTimeField(
        "creation date", auto_now_add=True, db_index=True
    )

    class Meta:
        ordering = ("created", "id")

    def __str__(self):
        return self.text[:STR_LENGTH]


class Follow(models.Model):
    """``user`` follows ``following``."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="follows"
    )
    following = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="followers"
    )

    class Meta:
        ordering = ("id",)
        constraints = [
            models.UniqueConstraint(
                fields=["user", "following"], name="unique_user_following_pair"
            ),
            models.CheckConstraint(
                condition=~models.Q(user=models.F("following")),
                name="prevent_self_follow",
            ),
        ]

    def __str__(self):
        return f"{self.user.username} follows {self.following.username}"
