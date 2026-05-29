import { Clock, MailWarning } from "lucide-react";
import type { FollowUpItem } from "@/types/followup";

interface FollowupCardProps {
  followup: FollowUpItem;
}

function priorityStyle(priority: string): string {
  switch (priority.toUpperCase()) {
    case "HIGH":
      return "bg-red-100 text-red-700";
    case "MEDIUM":
      return "bg-amber-100 text-amber-700";
    default:
      return "bg-slate-100 text-slate-700";
  }
}

export function FollowupCard({ followup }: FollowupCardProps) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-amber-200 hover:shadow-md">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <MailWarning className="h-4 w-4 shrink-0 text-amber-600" />
            <span
              className={`rounded-full px-2 py-0.5 text-xs font-medium ${priorityStyle(followup.priority)}`}
            >
              {followup.priority}
            </span>
          </div>
          <h3 className="mt-2 truncate font-semibold text-slate-900">{followup.subject}</h3>
          <p className="mt-1 truncate text-sm text-slate-500">{followup.sender}</p>
        </div>
        <div className="flex shrink-0 items-center gap-1 rounded-lg bg-slate-50 px-2 py-1 text-xs text-slate-600">
          <Clock className="h-3.5 w-3.5" />
          {followup.days_pending}d
        </div>
      </div>
      <p className="mt-3 text-sm leading-relaxed text-slate-600">{followup.recommendation}</p>
    </div>
  );
}
