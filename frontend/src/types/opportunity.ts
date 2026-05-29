export interface OpportunityItem {
  subject: string;
  sender: string;
  opportunity_type: string;
  score: number;
  recommendation: string;
}

export interface OpportunityResponse {
  success: boolean;
  message?: string | null;
  opportunities: OpportunityItem[];
}
