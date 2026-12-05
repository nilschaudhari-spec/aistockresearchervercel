"""User profile and settings schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    preferences: dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPreferencesUpdate(BaseModel):
    preferences: dict[str, Any] = Field(default_factory=dict)


class UserRoleUpdate(BaseModel):
    role: str = Field(pattern="^(viewer|researcher|analyst|admin)$")
