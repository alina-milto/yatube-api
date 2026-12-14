"""Tests for /api/v1/posts/."""
from http import HTTPStatus

import pytest

from posts.models import Post

pytestmark = pytest.mark.django_db

POSTS_URL = "/api/v1/posts/"


def detail_url(post):
    return f"{POSTS_URL}{post.id}/"


def test_anonymous_user_can_read_posts(anon_client, post):
    response = anon_client.get(POSTS_URL)

    assert response.status_code == HTTPStatus.OK
    assert response.data[0]["text"] == post.text
    assert response.data[0]["author"] == post.author.username


def test_posts_are_paginated_with_limit_and_offset(anon_client, author):
    for number in range(5):
        Post.objects.create(text=f"Post {number}", author=author)

    response = anon_client.get(POSTS_URL, {"limit": 2, "offset": 1})

    assert response.data["count"] == 5
    assert [item["text"] for item in response.data["results"]] == [
        "Post 3", "Post 2"
    ]


def test_limit_without_offset_is_paginated(anon_client, post):
    response = anon_client.get(POSTS_URL, {"limit": 1})
    assert response.data["count"] == 1


def test_newest_posts_come_first(anon_client, author):
    Post.objects.create(text="Old", author=author)
    Post.objects.create(text="New", author=author)

    response = anon_client.get(POSTS_URL)

    assert [item["text"] for item in response.data] == ["New", "Old"]


def test_anonymous_user_cannot_create_post(anon_client):
    response = anon_client.post(POSTS_URL, {"text": "Hello"})

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert not Post.objects.exists()


def test_create_post(author_client, author, group):
    response = author_client.post(
        POSTS_URL, {"text": "Hello", "group": group.id}
    )

    assert response.status_code == HTTPStatus.CREATED
    post = Post.objects.get(id=response.data["id"])
    assert post.author == author
    assert post.group == group


def test_post_text_is_required(author_client):
    response = author_client.post(POSTS_URL, {})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert "text" in response.data


def test_unknown_post_returns_404(anon_client):
    assert anon_client.get(f"{POSTS_URL}999/").status_code == (
        HTTPStatus.NOT_FOUND
    )


def test_author_can_update_post(author_client, post):
    response = author_client.patch(detail_url(post), {"text": "Edited"})

    assert response.status_code == HTTPStatus.OK
    post.refresh_from_db()
    assert post.text == "Edited"


def test_author_can_delete_post(author_client, post):
    response = author_client.delete(detail_url(post))

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert not Post.objects.filter(id=post.id).exists()


def test_other_user_cannot_update_post(reader_client, post):
    response = reader_client.patch(detail_url(post), {"text": "Hacked"})

    assert response.status_code == HTTPStatus.FORBIDDEN
    post.refresh_from_db()
    assert post.text == "First post"


def test_other_user_cannot_delete_post(reader_client, post):
    response = reader_client.delete(detail_url(post))

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert Post.objects.filter(id=post.id).exists()


def test_author_cannot_be_changed(author_client, post, reader):
    author_client.patch(detail_url(post), {"author": reader.username})
    post.refresh_from_db()
    assert post.author.username == "author"


def test_post_list_has_no_n_plus_one(anon_client, author, reader,
                                     django_assert_max_num_queries):
    for number in range(10):
        Post.objects.create(
            text=f"Post {number}", author=author if number % 2 else reader
        )

    with django_assert_max_num_queries(1):
        anon_client.get(POSTS_URL)
