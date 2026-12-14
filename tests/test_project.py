"""Tests for project-level pages and settings."""
import os
import subprocess
import sys
from http import HTTPStatus
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parent.parent / "yatube_api"


@pytest.mark.django_db
def test_redoc_page_opens(client):
    response = client.get("/redoc/")

    assert response.status_code == HTTPStatus.OK
    assert "redoc@2" in response.content.decode()


def test_app_does_not_start_without_secret_key():
    # Empty values also stop python-dotenv from reading them from .env
    env = {**os.environ, "SECRET_KEY": "", "DEBUG": "False",
           "DJANGO_SETTINGS_MODULE": "yatube_api.settings"}
    result = subprocess.run(
        [sys.executable, "-c", "import django; django.setup()"],
        cwd=PROJECT_DIR, env=env, capture_output=True, text=True,
    )

    assert result.returncode != 0
    assert "SECRET_KEY" in result.stderr
