"""Shared fixtures for the Yatube API tests."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from posts.models import Comment, Group, Post

User = get_user_model()


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    """Save uploaded images to a temporary folder."""
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture
def author():
    return User.objects.create_user(username="author", password="Pass-1234")


@pytest.fixture
def reader():
    return User.objects.create_user(username="reader", password="Pass-1234")


@pytest.fixture
def anon_client():
    return APIClient()


@pytest.fixture
def author_client(author):
    client = APIClient()
    client.force_authenticate(author)
    return client


@pytest.fixture
def reader_client(reader):
    client = APIClient()
    client.force_authenticate(reader)
    return client


@pytest.fixture
def group():
    return Group.objects.create(
        title="Cats", slug="cats", description="All about cats"
    )


@pytest.fixture
def post(author, group):
    return Post.objects.create(text="First post", author=author, group=group)


@pytest.fixture
def comment(author, post):
    return Comment.objects.create(text="Nice!", author=author, post=post)
