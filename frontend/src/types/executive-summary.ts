export interface ExtractedTask {
  task: string;
  priority: "HIGH" | "MEDIUM" | "LOW";
  deadline: string | null;
}

export interface KeyOpportunity {
  category: string;
  subject: string | null;
  sender: string | null;
  summary: string;
  priority: string;
}

export interface ExecutiveSummaryData {
  high_priority_emails: number;
  medium_priority_emails: number;
  low_priority_emails: number;
  pending_tasks: ExtractedTask[];
  key_opportunities: KeyOpportunity[];
  executive_brief: string;
}

export interface ExecutiveSummaryResponse {
  success: boolean;
  message?: string | null;
  executive_summary: ExecutiveSummaryData | null;
}
