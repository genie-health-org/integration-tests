"""Consumer service response schemas.

Mirrors TypeScript interfaces from:
- libs/core/src/lib/models/user-profile.model.ts

Validates against backend schemas from:
- services/consumer/app/schemas/profile.py
"""
from datetime import datetime
from typing import Optional, List, Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict


# Pet types matching frontend and backend
PetType = Literal["dog", "cat", "bird", "other"]


class ConsumerProfileResponse(BaseModel):
    """Matches ConsumerUserProfile from frontend and UserProfileResponse from backend."""
    user_id: UUID
    language: str
    display_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    onboarding_completed: bool
    onboarding_completed_at: Optional[datetime] = None
    has_seen_loyalty_intro: bool
    has_seen_insurance_prompt: bool
    has_pets: bool
    pet_types: List[str]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConsumerOnboardingStatusResponse(BaseModel):
    """Matches ConsumerOnboardingStatus from frontend and OnboardingStatusResponse from backend."""
    onboarding_completed: bool
    onboarding_completed_at: Optional[datetime] = None
    has_seen_loyalty_intro: bool
    has_seen_insurance_prompt: bool

    model_config = ConfigDict(from_attributes=True)
