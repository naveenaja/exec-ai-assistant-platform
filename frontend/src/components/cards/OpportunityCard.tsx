import { Sparkles } from "lucide-react";
import type { OpportunityItem } from "@/types/opportunity";

interface OpportunityCardProps {
  opportunity: OpportunityItem;
}

function scoreColor(score: number): string {
  if (score >= 80) return "bg-emerald-100 text-emerald-700";
  if (score >= 50) return "bg-amber-100 text-amber-700";
  return "bg-slate-100 text-slate-700";
}

export function OpportunityCard({ opportunity }: OpportunityCardProps) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-indigo-200 hover:shadow-md">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 shrink-0 text-amber-500" />
            <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-xs font-medium text-indigo-700">
              {opportunity.opportunity_type}
            </span>
          </div>
          <h3 className="mt-2 truncate font-semibold text-slate-900">
            {opportunity.subject}
          </h3>
          <p className="mt-1 truncate text-sm text-slate-500">{opportunity.sender}</p>
        </div>
        <span
          className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-bold ${scoreColor(opportunity.score)}`}
        >
          {opportunity.score}
        </span>
      </div>
      <p className="mt-3 text-sm leading-relaxed text-slate-600">
        {opportunity.recommendation}
      </p>
    </div>
  );
}
