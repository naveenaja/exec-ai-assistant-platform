"""Relationship intelligence schemas."""

from enum import Enum

from pydantic import BaseModel, Field


class RelationshipType(str, Enum):
    RECRUITMENT = "Recruitment"
    CLIENT = "Client"
    INVESTOR = "Investor"
    INTERNAL_TEAM = "Internal Team"
    VENDOR = "Vendor"
    NETWORKING = "Networking"
    STRATEGIC_PARTNERSHIP = "Strategic Partnership"


class ContactRelationship(BaseModel):
    name: str = Field(description="Contact display name")
    email: str = Field(description="Contact email address")
    importance_score: int = Field(ge=0, le=100, description="Relationship importance score")
    relationship_type: str = Field(description="AI-classified relationship category")
    last_contact_days: int = Field(ge=0, description="Days since last email from this contact")
    pending_followup: bool = Field(description="Whether a follow-up may be required")


class RelationshipResponse(BaseModel):
    success: bool = True
    message: str | None = None
    contacts: list[ContactRelationship] = Field(default_factory=list)


class LLMContactClassification(BaseModel):
    index: int
    relationship_type: str
    importance_score: int = Field(ge=0, le=100)
    pending_followup: bool = False


class LLMRelationshipBatchResult(BaseModel):
    contacts: list[LLMContactClassification] = Field(default_factory=list)
