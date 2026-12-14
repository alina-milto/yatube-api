"""Settings for running tests: a dummy secret key by default."""
import os

os.environ.setdefault(
    "SECRET_KEY", "test-secret-key-that-is-long-enough-for-jwt"
)

from .settings import *  # noqa: E402,F401,F403
