"""Consent recording — CLAUDE.md principle 5 and the architecture plan
section 7 (biometric-data handling): a versioned record of which consent
copy the user agreed to, and when, kept in our own domain Postgres (see
apps/api/app/models.py's ConsentRecord for why it isn't in Supabase's DB).
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .. import models
from ..db import get_db
from ..deps import CurrentUser, require_adult_verified_user

router = APIRouter(prefix="/consent", tags=["consent"])


class ConsentCreate(BaseModel):
    consent_version: str


@router.post("", status_code=status.HTTP_201_CREATED)
def record_consent(
    body: ConsentCreate,
    user: CurrentUser = Depends(require_adult_verified_user),
    db: Session = Depends(get_db),
) -> dict:
    db.add(models.ConsentRecord(user_id=uuid.UUID(user.id), consent_version=body.consent_version))
    db.commit()
    return {"status": "recorded"}
