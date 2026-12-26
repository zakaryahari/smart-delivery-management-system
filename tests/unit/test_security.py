from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.modules.auth.model import Role


def test_passwords():
    hashed = hash_password("StrongPassword123!")
    assert hashed.startswith("$argon2")
    assert verify_password("StrongPassword123!", hashed)
    assert not verify_password("wrong", hashed)
    assert not verify_password("wrong", "invalid hash")


def test_valid_token():
    token = create_access_token(SimpleNamespace(id=7, role=Role.LIVREUR))
    claims = decode_access_token(token)
    assert claims["sub"] == "7"
    assert claims["role"] == "LIVREUR"


@pytest.mark.parametrize(
    "case",
    ["expired", "tampered", "sub", "role", "exp", "bad_sub", "bad_role"],
)
def test_invalid_token(case):
    claims = {
        "sub": "7",
        "role": "LIVREUR",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
    }
    key = settings.jwt_secret_key.get_secret_value()
    if case == "expired":
        claims["exp"] = datetime.now(timezone.utc) - timedelta(minutes=1)
    elif case == "tampered":
        key = "different-secret-" * 4
    elif case == "bad_sub":
        claims["sub"] = "abc"
    elif case == "bad_role":
        claims["role"] = "ADMIN"
    else:
        del claims[case]
    token = jwt.encode(claims, key, algorithm="HS256")
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)
