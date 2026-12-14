"""Tests for /api/v1/follow/."""
from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model

from posts.models import Follow

pytestmark = pytest.mark.django_db

FOLLOW_URL = "/api/v1/follow/"
User = get_user_model()


def test_anonymous_user_cannot_see_follows(anon_client):
    assert anon_client.get(FOLLOW_URL).status_code == HTTPStatus.UNAUTHORIZED


def test_follow_user(reader_client, reader, author):
    response = reader_client.post(FOLLOW_URL, {"following": author.username})

    assert response.status_code == HTTPStatus.CREATED
    assert response.data == {"user": "reader", "following": "author"}
    assert Follow.objects.filter(user=reader, following=author).exists()


def test_cannot_follow_yourself(reader_client, reader):
    response = reader_client.post(FOLLOW_URL, {"following": reader.username})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert "following" in response.data
    assert not Follow.objects.exists()


def test_cannot_follow_twice(reader_client, reader, author):
    Follow.objects.create(user=reader, following=author)

    response = reader_client.post(FOLLOW_URL, {"following": author.username})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert Follow.objects.count() == 1


@pytest.mark.parametrize("data", [{}, {"following": "nobody"}])
def test_invalid_following(reader_client, data):
    response = reader_client.post(FOLLOW_URL, data)
    assert response.status_code == HTTPStatus.BAD_REQUEST


def test_user_sees_only_own_follows(reader_client, reader, author):
    Follow.objects.create(user=reader, following=author)
    Follow.objects.create(user=author, following=reader)

    response = reader_client.get(FOLLOW_URL)

    assert response.data == [{"user": "reader", "following": "author"}]


def test_search_follows_by_username(reader_client, reader, author):
    other = User.objects.create_user(username="someone")
    Follow.objects.create(user=reader, following=author)
    Follow.objects.create(user=reader, following=other)

    response = reader_client.get(FOLLOW_URL, {"search": "auth"})

    assert [item["following"] for item in response.data] == ["author"]
