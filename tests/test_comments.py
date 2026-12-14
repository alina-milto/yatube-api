"""Tests for /api/v1/posts/{post_id}/comments/."""
from http import HTTPStatus

import pytest

from posts.models import Comment, Post

pytestmark = pytest.mark.django_db


def comments_url(post):
    return f"/api/v1/posts/{post.id}/comments/"


def comment_url(comment):
    return f"{comments_url(comment.post)}{comment.id}/"


def test_anonymous_user_can_read_comments(anon_client, comment):
    response = anon_client.get(comments_url(comment.post))

    assert response.status_code == HTTPStatus.OK
    assert response.data[0]["text"] == comment.text


def test_only_comments_of_this_post_are_listed(anon_client, comment, author):
    other_post = Post.objects.create(text="Other", author=author)
    Comment.objects.create(text="Elsewhere", author=author, post=other_post)

    response = anon_client.get(comments_url(comment.post))

    assert [item["text"] for item in response.data] == ["Nice!"]


def test_create_comment(reader_client, reader, post):
    response = reader_client.post(comments_url(post), {"text": "Great"})

    assert response.status_code == HTTPStatus.CREATED
    comment = Comment.objects.get(id=response.data["id"])
    assert comment.author == reader
    assert comment.post == post


def test_anonymous_user_cannot_comment(anon_client, post):
    response = anon_client.post(comments_url(post), {"text": "Great"})
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_comment_to_unknown_post_returns_404(reader_client):
    response = reader_client.post(
        "/api/v1/posts/999/comments/", {"text": "Great"}
    )
    assert response.status_code == HTTPStatus.NOT_FOUND


def test_comment_from_another_post_returns_404(anon_client, comment, author):
    other_post = Post.objects.create(text="Other", author=author)
    response = anon_client.get(
        f"/api/v1/posts/{other_post.id}/comments/{comment.id}/"
    )
    assert response.status_code == HTTPStatus.NOT_FOUND


def test_author_can_update_comment(author_client, comment):
    response = author_client.patch(comment_url(comment), {"text": "Edited"})

    assert response.status_code == HTTPStatus.OK
    comment.refresh_from_db()
    assert comment.text == "Edited"


def test_other_user_cannot_change_comment(reader_client, comment):
    assert reader_client.patch(
        comment_url(comment), {"text": "Hacked"}
    ).status_code == HTTPStatus.FORBIDDEN
    assert reader_client.delete(
        comment_url(comment)
    ).status_code == HTTPStatus.FORBIDDEN
    assert Comment.objects.get(id=comment.id).text == "Nice!"


def test_author_can_delete_comment(author_client, comment):
    response = author_client.delete(comment_url(comment))

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert not Comment.objects.filter(id=comment.id).exists()
