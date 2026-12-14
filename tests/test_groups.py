"""Tests for /api/v1/groups/."""
from http import HTTPStatus

import pytest

pytestmark = pytest.mark.django_db

GROUPS_URL = "/api/v1/groups/"


def test_list_groups(anon_client, group):
    response = anon_client.get(GROUPS_URL)

    assert response.status_code == HTTPStatus.OK
    assert response.data == [{
        "id": group.id,
        "title": group.title,
        "slug": group.slug,
        "description": group.description,
    }]


def test_get_group(anon_client, group):
    response = anon_client.get(f"{GROUPS_URL}{group.id}/")
    assert response.data["slug"] == group.slug


def test_groups_are_read_only(author_client, group):
    response = author_client.post(
        GROUPS_URL, {"title": "Dogs", "slug": "dogs", "description": "Woof"}
    )
    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
