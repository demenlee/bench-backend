import secrets
from typing import Protocol

from app.config import Settings


class AuthenticationError(Exception):
    pass


class AuthorizationError(Exception):
    pass


class AdminAuthenticator(Protocol):
    def authenticate(self, token: str) -> str: ...


class StaticTokenAuthenticator:
    def __init__(self, expected_token: str) -> None:
        self.expected_token = expected_token

    def authenticate(self, token: str) -> str:
        if not secrets.compare_digest(token, self.expected_token):
            raise AuthorizationError
        return "local-super-admin"


def build_authenticator(settings: Settings) -> AdminAuthenticator:
    if settings.auth_provider == "static_token":
        return StaticTokenAuthenticator(settings.admin_static_token)
    raise RuntimeError("JWT 认证插件尚未配置")
