"""Age-gate enforcement — CLAUDE.md principle 5.

apps/api verifies JWTs issued by the self-hosted Supabase Auth (GoTrue)
service directly, using the shared JWT secret (HS256) — see
infra/supabase/ and the architecture plan, section 1 (Auth) and section 7.
date_of_birth travels in the token's `app_metadata` claim (mirrored there
from `user_metadata` at signup by a Postgres trigger, see
infra/supabase/volumes/db/age_gate_hook.sql) so no DB round-trip is
needed to enforce the gate on every request.

Deliberately NOT read from `user_metadata`: that field is GoTrue's
standard user-self-editable field (PATCH /auth/v1/user), so an
authenticated user could otherwise set an arbitrary date_of_birth after
signup with zero re-validation. `app_metadata` is admin/service-role
write only, so this value can't drift once the trigger sets it.

This is the *second* enforcement layer, not the only one: registration
itself is refused below 18 by a Postgres "before user created" hook
(infra/supabase/volumes/db/age_gate_hook.sql) — the earliest possible
point. This dependency exists so a token issued before a policy change,
or a stale/tampered client, can't bypass the gate on photo-touching
routes.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

import jwt
from arq.connections import ArqRedis
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import get_settings

bearer_scheme = HTTPBearer()


def get_arq_redis(request: Request) -> ArqRedis:
    """The app-lifetime job-enqueueing pool created in main.py's lifespan —
    one pool reused across requests rather than opening a connection per
    request."""
    return request.app.state.arq_redis


@dataclass(frozen=True)
class CurrentUser:
    id: str
    email: str | None
    date_of_birth: date | None


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> CurrentUser:
    settings = get_settings()
    try:
        payload: dict[str, Any] = jwt.decode(
            credentials.credentials,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            audience="authenticated",  # GOTRUE_JWT_AUD in infra/supabase
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        ) from exc

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload"
        )

    app_metadata = payload.get("app_metadata") or {}
    dob_raw = app_metadata.get("date_of_birth")
    date_of_birth = date.fromisoformat(dob_raw) if dob_raw else None

    return CurrentUser(id=user_id, email=payload.get("email"), date_of_birth=date_of_birth)


def require_adult_verified_user(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    settings = get_settings()

    if user.date_of_birth is None:
        # Should be unreachable — the Postgres signup hook requires
        # date_of_birth at registration — but fail closed if it's ever
        # missing rather than assume adulthood.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Age verification is required.",
        )

    today = date.today()
    dob = user.date_of_birth
    age_years = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    if age_years < settings.min_age_years:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This service is restricted to users 18 and older.",
        )
    return user
