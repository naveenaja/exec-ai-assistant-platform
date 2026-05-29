"""AI opportunity detection schemas."""

from enum import Enum

from pydantic import BaseModel, Field


class OpportunityType(str, Enum):
    RECRUITMENT = "Recruitment"
    CLIENT_OPPORTUNITY = "Client Opportunity"
    INVESTOR_DISCUSSION = "Investor Discussion"
    STRATEGIC_PARTNERSHIP = "Strategic Partnership"
    NETWORKING = "Networking"
    BUSINESS_OPPORTUNITY = "Business Opportunity"


class OpportunityItem(BaseModel):
    subject: str = Field(description="Email subject line")
    sender: str = Field(description="Email sender")
    opportunity_type: str = Field(description="Detected opportunity category")
    score: int = Field(ge=0, le=100, description="Opportunity score from 0 to 100")
    recommendation: str = Field(description="Recommended executive action")


class OpportunityResponse(BaseModel):
    success: bool = True
    message: str | None = None
    opportunities: list[OpportunityItem] = Field(default_factory=list)


class LLMSingleOpportunityResult(BaseModel):
    opportunity_type: str
    score: int = Field(ge=0, le=100)
    recommendation: str
    is_opportunity: bool | None = None
