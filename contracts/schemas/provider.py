"""Provider service response schemas.

Mirrors TypeScript interfaces from:
- libs/core/src/lib/models/user-profile.model.ts

Validates against backend schemas from:
- services/provider/app/schemas/profile.py
"""
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class ProviderProfileResponse(BaseModel):
    """Matches ProviderUserProfile from frontend."""
    provider_id: UUID
    language: str
    display_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    specialty: Optional[str] = None
    bio: Optional[str] = None
    onboarding_completed: bool
    onboarding_completed_at: Optional[datetime] = None
    has_seen_verification_intro: bool
    has_seen_earnings_intro: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProviderOnboardingStatusResponse(BaseModel):
    """Matches ProviderOnboardingStatus from frontend."""
    onboarding_completed: bool
    onboarding_completed_at: Optional[datetime] = None
    has_seen_verification_intro: bool
    has_seen_earnings_intro: bool

    model_config = ConfigDict(from_attributes=True)


class ServiceTypeDetail(BaseModel):
    """Single service type with H3 index."""
    service_category: str
    service_type: str
    h3_index: Optional[str] = None


class ProviderServiceTypesResponse(BaseModel):
    """Provider service types list."""
    provider_id: UUID
    service_types: List[str]
    service_details: List[ServiceTypeDetail]


class LocationResponse(BaseModel):
    """Provider location response."""
    provider_id: str
    latitude: float
    longitude: float
    address: Optional[str] = None
    service_radius_km: float = 10.0


class ProviderResponse(BaseModel):
    """Full provider record response."""
    id: UUID
    keycloak_id: str
    name: str
    business_name: Optional[str] = None
    email: Optional[str] = None
    phone: str
    is_available: bool
    is_verified: bool
    verification_level: str
    avg_rating: float
    total_ratings: int
    has_location: bool
