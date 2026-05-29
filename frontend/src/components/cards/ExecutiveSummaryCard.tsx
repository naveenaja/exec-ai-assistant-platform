import { Briefcase, Mail, Target, TrendingUp } from "lucide-react";
import type { ExecutiveSummaryData } from "@/types/executive-summary";

interface ExecutiveSummaryCardProps {
  summary: ExecutiveSummaryData;
}

export function ExecutiveSummaryCard({ summary }: ExecutiveSummaryCardProps) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4 flex items-center gap-2">
        <Briefcase className="h-5 w-5 text-indigo-600" />
        <h2 className="text-lg font-semibold text-slate-900">Executive Brief</h2>
      </div>

      <p className="leading-relaxed text-slate-700">{summary.executive_brief}</p>

      <div className="mt-6 grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl bg-slate-50 p-4">
          <div className="flex items-center gap-2 text-slate-500">
            <Mail className="h-4 w-4" />
            <span className="text-xs font-medium uppercase tracking-wide">Medium</span>
          </div>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {summary.medium_priority_emails}
          </p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4">
          <div className="flex items-center gap-2 text-slate-500">
            <Target className="h-4 w-4" />
            <span className="text-xs font-medium uppercase tracking-wide">Low</span>
          </div>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {summary.low_priority_emails}
          </p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4">
          <div className="flex items-center gap-2 text-slate-500">
            <TrendingUp className="h-4 w-4" />
            <span className="text-xs font-medium uppercase tracking-wide">Key Ops</span>
          </div>
          <p className="mt-2 text-2xl font-bold text-slate-900">
            {summary.key_opportunities.length}
          </p>
        </div>
      </div>

      {summary.pending_tasks.length > 0 && (
        <div className="mt-6">
          <h3 className="mb-3 text-sm font-semibold text-slate-900">Pending Tasks</h3>
          <ul className="space-y-2">
            {summary.pending_tasks.slice(0, 5).map((task) => (
              <li
                key={`${task.task}-${task.priority}`}
                className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2 text-sm"
              >
                <span className="text-slate-700">{task.task}</span>
                <span className="rounded-full bg-indigo-100 px-2 py-0.5 text-xs font-medium text-indigo-700">
                  {task.priority}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
