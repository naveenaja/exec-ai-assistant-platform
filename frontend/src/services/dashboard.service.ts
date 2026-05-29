import api from "./api";
import type { ExecutiveSummaryResponse } from "@/types/executive-summary";
import type { FollowUpResponse } from "@/types/followup";
import type { OpportunityResponse } from "@/types/opportunity";
import type { RelationshipResponse } from "@/types/relationship";

export async function fetchExecutiveSummary(): Promise<ExecutiveSummaryResponse> {
  const { data } = await api.get<ExecutiveSummaryResponse>(
    "/google/gmail/executive-summary",
  );
  return data;
}

export async function fetchFollowups(limit = 10): Promise<FollowUpResponse> {
  const { data } = await api.get<FollowUpResponse>("/google/gmail/followups", {
    params: { limit },
  });
  return data;
}

export async function fetchOpportunities(limit = 10): Promise<OpportunityResponse> {
  const { data } = await api.get<OpportunityResponse>(
    "/google/gmail/opportunities",
    { params: { limit } },
  );
  return data;
}

export async function fetchRelationships(limit = 20): Promise<RelationshipResponse> {
  const { data } = await api.get<RelationshipResponse>(
    "/google/gmail/relationships",
    { params: { limit } },
  );
  return data;
}
