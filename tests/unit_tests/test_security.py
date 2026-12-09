from datetime import UTC, datetime, timedelta

import jwt
import pytest

import app.core.security
from app.core.config import settings


def test_password_hash_doesn_not_return_plain_password() -> None:
    hashed = app.core.security.hash_password("my-password")

    assert hashed != "my-password"
    assert hashed.startswith("$argon2")

def test_hash_password_generate_different_hashed() -> None:
    assert app.core.security.hash_password("same") != app.core.security.hash_password("same")

def test_verify_password_with_correct_password_returns_true() -> None:
    # Arrange
    hashed = app.core.security.hash_password("test_password")

    # Act
    result = app.core.security.verify_password("test_password", hashed)

    # Assert
    assert result is True

def test_wrong_password_verify_returns_wrong() -> None:
    # Arrange
    hashed = app.core.security.hash_password("Password")

    # Act
    result = app.core.security.verify_password("Wrong-Password", hashed)

    # Assert
    assert result is False


# ------------------- Access Token test -------------------

def test_access_token_roundtrip_keeps_claims() -> None:
    token = app.core.security.create_access_token("123", "admin")

    payload = app.core.security.decode_access_token(token)

    assert payload["sub"] == "123"
    assert payload["role"] == "admin"


def test_expired_access_token_is_rejected(monkeypatch: pytest.MonekyPatch) -> None:
    monkeypatch.setattr(settings, "access_token_minutes", -1)
    token = app.core.security.create_access_token("123", "user")

    with pytest.raises(jwt.ExpiredSignatureError):
        app.core.security.decode_access_token(token)

def test_token_with_other_secret_is_rejected() -> None:
    forged = jwt.encode({
        "sub": "123",
        "exp": datetime.now(UTC) + timedelta(minutes=5)
    }, "attacker-secret-hs256", algorithm="HS256")

    with pytest.raises(jwt.InvalidSignatureError):
        app.core.security.decode_access_token(forged)

@pytest.mark.parametrize("token", ["abc", "another-token", "x" * 100])
def test_hash_refresh_token_is_deterministic_sha256_hex(token: str) -> None:
    first = app.core.security.hash_refresh_token(token)
    second = app.core.security.hash_refresh_token(token)

    assert first == second
    assert len(first) == 64 == len(second)