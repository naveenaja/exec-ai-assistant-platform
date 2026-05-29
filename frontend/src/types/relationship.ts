export interface ContactRelationship {
  name: string;
  email: string;
  importance_score: number;
  relationship_type: string;
  last_contact_days: number;
  pending_followup: boolean;
}

export interface RelationshipResponse {
  success: boolean;
  message?: string | null;
  contacts: ContactRelationship[];
}
