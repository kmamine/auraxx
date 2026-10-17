"""Unit tests for the age-gate dependency chain (apps/api/app/deps.py),
using a synthetically-signed JWT shaped like what self-hosted Supabase
Auth (GoTrue) issues — no live Supabase stack required.
"""

from __future__ import annotations

import uuid
from datetime import date

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from apps.api.app import deps
from apps.api.app.config import Settings

TEST_SECRET = "test-secret-at-least-32-characters-long"


@pytest.fixture(autouse=True)
def _patch_settings(monkeypatch):
    settings = Settings(supabase_jwt_secret=TEST_SECRET, min_age_years=18)
    monkeypatch.setattr(deps, "get_settings", lambda: settings)


def _make_token(*, date_of_birth: str | None, aud: str = "authenticated") -> str:
    payload = {
        "sub": str(uuid.uuid4()),
        "email": "client@example.com",
        "aud": aud,
        "role": "authenticated",
        "app_metadata": {"date_of_birth": date_of_birth} if date_of_birth else {},
    }
    return jwt.encode(payload, TEST_SECRET, algorithm="HS256")


def _creds(token: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


def test_get_current_user_decodes_valid_token():
    token = _make_token(date_of_birth="1990-01-01")
    user = deps.get_current_user(_creds(token))
    assert user.email == "client@example.com"
    assert user.date_of_birth == date(1990, 1, 1)


def test_get_current_user_rejects_bad_signature():
    token = jwt.encode(
        {"sub": str(uuid.uuid4()), "aud": "authenticated"}, "wrong-secret", algorithm="HS256"
    )
    with pytest.raises(HTTPException) as exc_info:
        deps.get_current_user(_creds(token))
    assert exc_info.value.status_code == 401


def test_get_current_user_ignores_user_metadata_date_of_birth():
    """Regression test for the CSO finding: user_metadata is GoTrue's
    self-editable field, so a tampered token carrying date_of_birth only
    in user_metadata (never mirrored into app_metadata) must not be
    trusted -- it should read as unset, not as the attacker-chosen value."""
    token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "email": "client@example.com",
            "aud": "authenticated",
            "role": "authenticated",
            "user_metadata": {"date_of_birth": "2015-01-01"},
            "app_metadata": {},
        },
        TEST_SECRET,
        algorithm="HS256",
    )
    user = deps.get_current_user(_creds(token))
    assert user.date_of_birth is None


def test_get_current_user_rejects_wrong_audience():
    token = _make_token(date_of_birth="1990-01-01", aud="some-other-audience")
    with pytest.raises(HTTPException) as exc_info:
        deps.get_current_user(_creds(token))
    assert exc_info.value.status_code == 401


def test_require_adult_verified_user_allows_adult():
    user = deps.CurrentUser(id="u1", email="a@example.com", date_of_birth=date(1990, 1, 1))
    assert deps.require_adult_verified_user(user) is user


def test_require_adult_verified_user_rejects_minor():
    seventeen_years_ago = date.today().replace(year=date.today().year - 17)
    user = deps.CurrentUser(id="u1", email="a@example.com", date_of_birth=seventeen_years_ago)
    with pytest.raises(HTTPException) as exc_info:
        deps.require_adult_verified_user(user)
    assert exc_info.value.status_code == 403


def test_require_adult_verified_user_fails_closed_without_dob():
    user = deps.CurrentUser(id="u1", email="a@example.com", date_of_birth=None)
    with pytest.raises(HTTPException) as exc_info:
        deps.require_adult_verified_user(user)
    assert exc_info.value.status_code == 403
