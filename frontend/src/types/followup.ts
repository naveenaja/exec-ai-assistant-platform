export interface FollowUpItem {
  subject: string;
  sender: string;
  priority: string;
  days_pending: number;
  recommendation: string;
}

export interface FollowUpResponse {
  success: boolean;
  message?: string | null;
  follow_ups: FollowUpItem[];
}
