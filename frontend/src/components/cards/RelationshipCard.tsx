import { UserCircle } from "lucide-react";
import type { ContactRelationship } from "@/types/relationship";

interface RelationshipCardProps {
  contact: ContactRelationship;
}

function scoreColor(score: number): string {
  if (score >= 80) return "text-emerald-600";
  if (score >= 50) return "text-amber-600";
  return "text-slate-500";
}

export function RelationshipCard({ contact }: RelationshipCardProps) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-indigo-200 hover:shadow-md">
      <div className="flex items-start gap-3">
        <div className="rounded-full bg-indigo-50 p-2">
          <UserCircle className="h-5 w-5 text-indigo-600" />
        </div>
        <div className="min-w-0 flex-1">
          <div className="flex items-start justify-between gap-2">
            <div className="min-w-0">
              <h3 className="truncate font-semibold text-slate-900">{contact.name}</h3>
              <p className="truncate text-sm text-slate-500">{contact.email}</p>
            </div>
            <span className={`text-lg font-bold ${scoreColor(contact.importance_score)}`}>
              {contact.importance_score}
            </span>
          </div>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700">
              {contact.relationship_type}
            </span>
            <span className="text-xs text-slate-500">
              Last contact {contact.last_contact_days}d ago
            </span>
            {contact.pending_followup && (
              <span className="rounded-full bg-amber-100 px-2 py-0.5 text-xs font-medium text-amber-700">
                Follow-up needed
              </span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
