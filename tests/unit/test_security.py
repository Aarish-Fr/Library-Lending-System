from datetime import datetime, timedelta, timezone

import jwt
import pytest

from library_lending.core.config import settings
from library_lending.users.errors import InvalidTokenError
from library_lending.users.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

OTHER_SECRET = "y" * 40


def _minutes_from_now(minutes: int) -> datetime:
    """A UTC datetime; use a negative number for a time in the past."""
    return datetime.now(timezone.utc) + timedelta(minutes=minutes)


def _make_token(
    claims: dict,
    secret: str = settings.jwt_secret_key,
    algorithm: str = settings.jwt_algorithm,
) -> str:
    """Sign arbitrary claims. Defaults produce a token the server would accept."""
    return jwt.encode(claims, secret, algorithm=algorithm)


# --- passwords ---------------------------------------------------------------

def test_hash_is_not_the_plain_password() -> None:
    assert hash_password("password") != "password"


def test_verify_password_accepts_correct_and_rejects_wrong() -> None:
    hashed = hash_password("password")

    assert verify_password("password", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_hashing_same_password_twice_gives_different_hashes() -> None:
    hashed_1 = hash_password("password")
    hashed_2 = hash_password("password")

    assert hashed_1 != hashed_2
    assert verify_password("password", hashed_1) is True
    assert verify_password("password", hashed_2) is True


# --- tokens: happy path ------------------------------------------------------

def test_create_then_decode_returns_same_id() -> None:
    assert decode_access_token(create_access_token(5)) == 5


def test_helper_token_with_correct_secret_is_accepted() -> None:
    # Control test: proves _make_token's defaults build a token the server
    # accepts, so the failure tests below can only fail for their one defect.
    token = _make_token({"sub": "5", "exp": _minutes_from_now(5)})

    assert decode_access_token(token) == 5


# --- tokens: rejections ------------------------------------------------------

def test_garbage_string_is_rejected() -> None:
    with pytest.raises(InvalidTokenError):
        decode_access_token("abcdefghijklmnop")


def test_tampered_payload_is_rejected() -> None:
    parts = create_access_token(5).split(".")
    forged = _make_token(
        {"sub": "999", "exp": _minutes_from_now(5)}, secret=OTHER_SECRET
    )
    parts[1] = forged.split(".")[1]  # swap in the payload, keep the old signature

    with pytest.raises(InvalidTokenError):
        decode_access_token(".".join(parts))


def test_token_signed_with_other_secret_is_rejected() -> None:
    token = _make_token(
        {"sub": "5", "exp": _minutes_from_now(5)}, secret=OTHER_SECRET
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_token_signed_with_other_algorithm_is_rejected() -> None:
    token = _make_token({"sub": "5", "exp": _minutes_from_now(5)}, algorithm="HS512")

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_expired_token_is_rejected() -> None:
    token = _make_token({"sub": "5", "exp": _minutes_from_now(-3)})

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_token_without_exp_is_rejected() -> None:
    token = _make_token({"sub": "5"})

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_token_without_sub_is_rejected() -> None:
    token = _make_token({"exp": _minutes_from_now(5)})

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_token_with_non_numeric_sub_is_rejected() -> None:
    token = _make_token({"sub": "abc", "exp": _minutes_from_now(5)})

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)